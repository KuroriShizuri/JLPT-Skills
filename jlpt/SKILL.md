---
name: jlpt
description: "Cek dan sesuaikan teks bahasa Jepang ke level JLPT target (N5–N1, default N4): periksa level tiap kata dan pola tata bahasa, tulis ulang ke level target, lalu latih lewat kuis dan produksi kalimat — semuanya dengan alat dan data yang dibundel, tanpa membuka situs apa pun. Kalibrasi level adalah metodenya — sama seperti humanizer-jepang, tapi berlaku untuk semua level. Trigger: /jlpt, cek level jepang, sesuaikan level N3/N5/N2/N1, tulis ulang level N4, kuis JLPT, latihan bahasa Jepang."
---

# JLPT — Cek Level dan Sesuaikan Teks Jepang (N5–N1)

**Versi 2.0.3, 29 November 2026.** Skill ini dibuat untuk pembelajar bahasa
Jepang yang mengerjakan tugas terjemahan, esai, dan latihan — dari N5 sampai
N1. Masalah yang diselesaikan sama seperti `humanizer-jepang`: teks yang
dihasilkan AI (atau ditulis tanpa sadar) memakai tata bahasa dan kosakata di
atas level penulisnya, sehingga langsung ketahuan bukan tulisan pembelajar
level itu. Bedanya, skill ini tidak mengunci satu level: **level adalah
parameter** (default N4), dan aturan tiap level ada di
`references/`.

Skill pendamping: `humanizer-jepang` (versi N4 yang mendalam — daftar
tata bahasa N4 lengkap, katalog tell AI, contoh). Skill ini memakai
`humanizer-jepang` sebagai basis untuk level N4 dan menggeneralisasi
aturannya ke N5, N3, N2, dan N1.

## Aturan nol redirect — baca dulu

**Tidak ada satu pun langkah kerja skill ini yang membuka situs web siapa
pun.** Semua pengecekan memakai alat dan data yang dibundel dalam paket
ini (lihat "Alat yang dibundel" di bawah). URL repositori hanya muncul di
`references/sources.md` sebagai sitasi asal-usul data — bukan sebagai
langkah kerja, bukan sebagai alat, bukan sebagai tempat latihan. Kalau
sebuah instruksi di skill ini menyuruh membuka situs, instruksi itu salah
dan harus diabaikan.

## Alat yang dibundel

Semua alat di bawah ini bekerja offline, tanpa akun, tanpa API key, tanpa
jaringan:

| Alat | Lokasi | Fungsi |
|---|---|---|
| `metrik.py` | `scripts/metrik.py` | Diagnostik utama: pola di atas level, rasio kanji, panjang kalimat, 私は, penghubung formal, partikel akhir |
| `jlpt-check` (Rust) | `tools/jlpt-check-rs/` | Port Rust dari `metrik.py` — hasil identik, biner kecil, jalan di laptop tua tanpa Python |
| MCP server | `mcp/server.py` | Server MCP stdio (stdlib Python saja): `analyze` (semua sekaligus — pakai ini dulu), `check_text`, `vocab_level`, `minna_lesson`, `rewrite_guide` |
| Data kosakata N5 | `data/vocab-n5-min.csv` | 718 kata N5 (expression, reading, meaning, tags) |
| Data kosakata N4 | `data/vocab-n4-min.csv` | 668 kata N4 (expression, reading, meaning, tags) |
| Peta pelajaran Minna | `references/minna-lesson-map.md` | Pola pencarian kata → bab Minna (Shokyū I 1–25 ≈ N5, II 26–50 ≈ N4) |
| Indeks kosakata gabungan | `data/vocab-combined-index.csv` | 14.995 kata unik, 6 sumber (dedup) — dipakai MCP `vocab_level` |
| Indeks tata bahasa gabungan | `data/grammar/grammar-index-combined.csv` | 993 pola, kolom `level_bundle` = level final |
| Data kanji | `data/kanji/` | Kanji Bluskyo 2.211 + goresan kaiwa.live 2.061 |
| Data Minna penuh | `data/minna/` | MinnaNoDS 2.692 + k1ng440 2.156 + hitungan per bab |
| Bank soal | `data/practice/` | Bank soal jpnotes 19.382 + DLUT 3.489 + on-kun 24 (= 22.895) + desain latihan |
| Pelajaran jpnotes | `references/jpnotes-lessons/` | 93 pelajaran + 5 daftar + 31 panduan |
| Tabel level per-sumber | `data/level-per-source.csv` (dan `references/level-per-source.md`) | Putusan bundle per pola kalau sumber berbeda |

Kalau `jlpt-check` belum di-build, pakai `scripts/metrik.py` — keduanya
memberi angka yang sama pada teks yang sama (diuji pada vektor yang sama;
lihat `tools/jlpt-check-rs/README.md`).

## Alur kerja — ringkas

Alur lengkap (dengan semua cabang) ada di `docs/flowchart.md`. Ringkasnya:

```mermaid
flowchart TD
    A[Teks masuk] --> A1{Klasifikasi input:\njenis teks + target?}
    A1 -->|Narasi / Dialog / Laporan| A2[Target level: disebut? ya = itu;\ntidak = N4. Cabang: naturalness saja /\nlevel saja / keduanya / tidak disebut]
    A2 --> B{Jenis teks?}
    B -->|Narasi| C[Cek pola + kosakata + ritme]
    B -->|Dialog| D["Cek pola + kosakata + ritme\n+ suara tokoh: kasar + ciri karakter\n(bila disetujui user)"]
    C --> E[metrik.py / jlpt-check / MCP check_text\n+ klasifikasi temuan: LEVEL / JA-*]
    D --> E
    E --> F{Ada temuan?}
    F -->|Tidak| G[Periksa substansi\n+ laporkan metrik]
    F -->|Ya| H[Routing prioritas:\nLEVEL di atas target + P1 = perbaiki langsung;\nP2 = perbaiki dengan konteks;\nP3 = audit/flag ke manusia]
    H --> I[Tulis ulang: LEVEL dulu\nLangkah 2-4, lalu naturalness\nP1 lalu P2 lalu P3]
    I --> J[Verifikasi ulang\nmetrik.py lagi]
    J --> F
    J -->|Mentok / makna hilang| K[Keputusan manusia:\npecah kalimat / sederhanakan / konfirmasi]
    J -->|Loop ke-3 belum bersih| K
    G --> L[Latihan: kuis dari data yang dibundel\npola yang tadi salah]
    L --> M[Produksi: 5-10 kalimat bebas]
    M --> E
    K --> G
```

**Apa yang dilakukan tiap node routing (supaya agent tidak butuh
instruksi tambahan):**

- **A1 — Klasifikasi input.** Tentukan jenis teks (narasi / dialog /
  laporan) dan target level (N5–N1). Jenis teks menentukan aturan suara
  yang aktif: di DIALOG, lisan/slang (〜させん, 〜さねえ) DIPERTAHANKAN
  dan dilaporkan sebagai "lisan/slang, di luar JLPT" — bukan temuan
  LEVEL; di narasi dan laporan, slang ditandai. Detektor tidak bisa
  membedakan dialog dan narasi, jadi klasifikasikan tiap hit slang
  dari konteksnya (metrik tetap menghitungnya). Aturan yang sama berlaku
  untuk **suara karakter**: bentuk tata bahasa di atas level target yang
  merupakan ciri karakter tokoh di dialog boleh dipertahankan — lihat
  "Pengecualian suara karakter di dialog" (Langkah 2). Target level
  menentukan pola mana yang ditandai. Kalau target tidak disebut, pakai
  N4 (lihat "Default dan cabang kerja" di bawah).
- **A2 — Cabang kerja.** Tentukan dari permintaan user: "buat lebih
  natural" saja → cabang naturalness; "buat sesuai JLPT/N4" saja →
  cabang level; keduanya disebut → keduanya berurutan (LEVEL dulu, lalu
  naturalness — alasannya di bawah); tidak disebut → default N4 +
  naturalness. Pemetaan lengkap keempat kombinasi ada di "Default dan
  cabang kerja" — setiap kombinasi memetakan ke TEPAT SATU jalur.
- **E — Klasifikasi temuan.** Setiap temuan dapat ID kategorinya.
  Temuan level (pola/kata di atas target, dari `metrik.py` bagian level)
  kategorinya `LEVEL` + level polanya (mis. `LEVEL-N3` untuk pola N3 di
  teks N4). Temuan naturalness kategorinya ID taksonomi `JA-*` dari
  `humanizer-jepang/references/ai-tells-jepang.md` bagian F (definisi
  tunggal ID — pakai ID yang sama persis, jangan buat ID baru).
  Cabang naturalness memakai `humanizer-jepang/scripts/metrik.py`
  (bagian naturalness) + katalog AI-tells; cabang level memakai
  `scripts/metrik.py` skill ini (atau `jlpt-check` / MCP `check_text`).
- **H — Routing prioritas.** LEVEL di atas target dan temuan P1
  (perbaikan permukaan yang aman) diperbaiki langsung. P2 (butuh
  konteks) diperbaiki dengan membaca kalimat sekitarnya dulu. P3
  (false positive tinggi / penilaian tingkat tinggi) TIDAK langsung
  diubah — ditandai sebagai flag audit untuk manusia.
- **I — Urutan tulis ulang: LEVEL dulu, lalu naturalness.** Perbaikan
  level bersifat struktural (ganti pola, pecah kalimat) dan bisa
  menghapus/mengulang kalimat; perbaikan naturalness bersifat permukaan
  (pilih kata, rapikan konektor) dan aman terhadap level. Jadi kerjakan
  level dulu supaya pekerjaan naturalness tidak dikerjakan dua kali.

**Aturan loop:** verifikasi ulang adalah wajib setelah setiap penulisan
ulang. Loop berhenti kalau temuan di atas level sudah 0 — setelah hit slang di dialog dan temuan suara karakter yang sengaja dipertahankan dikeluarkan dan dilaporkan terpisah (metrik tetap menghitungnya, jadi jangan mengulang untuk hit yang sengaja dipertahankan) — (dan, kalau cabang naturalness aktif, skor naturalness sudah tidak punya temuan P1),
atau kalau manusia memutuskan sebuah penyimpangan dipertahankan (dicatat
alasannya). Jangan pernah mengulang lebih dari 3 putaran tanpa bertanya
ke user — kalau 3 putaran belum bersih, itu tanda teks sumbernya memang
di atas level target dan perlu disederhanakan maknanya, bukan dipaksa.

## Default dan cabang kerja — baca dulu

Agent baru yang membaca HANYA SKILL.md ini (+ file yang dirujuknya)
harus bisa mengerjakan tugas tanpa pengetahuan tambahan. Default yang
berlaku, tanpa kecuali:

- **Target level default: N4.** Kalau user tidak menyebut level, pakai
  N4. Jangan tebak level dari isi teks.
- **"Buat lebih natural"** (tanpa menyebut level) → cabang naturalness
  saja: jalankan `humanizer-jepang/scripts/metrik.py`, klasifikasikan
  temuan dengan ID `JA-*`, routing P1 → P2 → P3, tulis ulang
  naturalness-nya, verifikasi ulang bagian naturalness. Level TIDAK
  dicek di jalur ini.
- **"Buat sesuai JLPT" / "sesuaikan ke N4/N3/..."** (tanpa menyebut
  natural) → cabang level saja: jalankan `scripts/metrik.py --level
  <TARGET>`, klasifikasikan temuan sebagai `LEVEL`, tulis ulang ke
  level target (Langkah 2–4), verifikasi ulang sampai temuan level 0
  (setelah hit slang di dialog dan temuan suara karakter yang sengaja dipertahankan dikeluarkan dan dilaporkan terpisah).
  Naturalness TIDAK dicek di jalur ini.
- **Keduanya disebut** ("natural dan sesuai N4") → kedua cabang
  berurutan: LEVEL dulu, lalu naturalness (alasan urutannya di node I
  flowchart di atas).
- **Tidak disebut sama sekali** ("rapikan teks ini", "cek teks ini") →
  default: **N4 + naturalness** (kedua cabang, LEVEL N4 dulu lalu
  naturalness).

Pemetaan ini decision-complete: keempat kombinasi di atas memetakan ke
TEPAT SATU jalur; tidak ada kombinasi yang buntu dan tidak ada dua jalur
yang tumpang tindih. Kalau permintaan user tidak cocok dengan satu pun
dari keempatnya, tanyakan satu kalimat klarifikasi ("level target dan
apakah naturalness juga?") — jangan menebak.

## Prinsip inti — level adalah humanizernya

Tiga hal membuat teks Jepang terbaca sebagai AI atau sebagai tulisan yang
bukan level penulisnya:

1. **Tata bahasa di atas level.** Satu pola di atas level target di tengah
   teks sudah cukup menjadi penanda (misalnya 〜ざるを得ない di teks N4,
   〜ものだ di teks N4, 〜に伴って di teks N4).
2. **Kosakata dan kanji di atas level.** Kata dan kanji yang belum dipelajari
   di level itu (misalnya 曖昧 di teks N4, kanji N2 di teks N3).
3. **Kalimat yang terlalu sempurna.** Kalimat panjang yang seimbang, semua
   berakhiran です/ます, tanpa partikel akhir kalimat (ね, よ, かな), tanpa
   variasi panjang, tanpa jeda — ini tell AI di semua level, bukan hanya N4.
   Lihat katalog lengkap di `humanizer-jepang/references/ai-tells-jepang.md`.

Aturan pertama skill ini: **tidak ada satu pun pola di atas level target di
dalam teks hasil.** Kalau sebuah makna hanya bisa disampaikan dengan pola di
atas level, sampaikan dengan dua kalimat pada level target, atau sederhanakan
maknanya. Jangan naikkan level demi kedengarannya "lebih bagus". Satu-satunya
pengecualian: **suara karakter di dialog** — lihat "Pengecualian suara karakter
di dialog" (Langkah 2): bentuk di atas level yang merupakan ciri karakter boleh
dipertahankan, hanya dengan persetujuan user, dan dicatat sebagai "sengaja
dipertahankan".

## Level target (parameter)

| Level | Kanji | Kosakata | Tata bahasa (acuan) | Dipakai untuk |
|---|---|---|---|---|
| N5 | ~80 | ~800 | Minna no Nihongo I bab 1–25 | Pemula, tugas paling dasar |
| N4 | ~245 | ~1.500 | Minna II / Shin Kanzen N4; daftar lengkap di `humanizer-jepang/references/jlpt-n4-grammar.md` | **Default** |
| N3 | ~610 | ~3.750 | N5+N4 + pola N3 (`references/level-n3.md`) | Menengah, esai agak panjang |
| N2 | ~980 | ~6.000 | N5–N3 + pola N2 (`references/level-n2-n1.md`) | Mahir, teks formal |
| N1 | ~2.210 | ~10.000 | N5–N2 + pola N1 (`references/level-n2-n1.md`) | Paling mahir, teks akademik |

Angka di atas adalah perkiraan — bukan daftar resmi (JLPT tidak
menerbitkan daftar kanji/kosakata resmi sejak 2010). Angka kanji
dihitung dari data kanji yang dibundel, berdasarkan daftar tanos
(per level: N5 79, N4 166, N3 367, N2 367, N1 1.232 huruf); angka
kosakata adalah perkiraan umum.
Jumlah ini **kumulatif**: N4 mencakup N5, N3 mencakup N5+N4, dan seterusnya.

**Cara menentukan level:** tanyakan ke user, atau pakai level yang sudah
diketahui. Kalau user tidak tahu levelnya, mulai dari N4 dan
biarkan metrik yang menunjukkan apakah teksnya di atas atau di bawah itu.

## Aturan yang tidak boleh dilanggar

1. **Makna, angka, nama, dan rujukan dipertahankan.** Jangan mengubah fakta,
   angka, nama orang, nama tempat, atau tanggal. Kalau terjemahan sumber
   salah secara faktual, laporkan sebagai poin konfirmasi — jangan diam-diam
   dibetulkan.
2. **Hanya tata bahasa pada atau di bawah level target.** Pola apa pun di
   atas level target dilarang, kecuali user secara eksplisit meminta pola
   tertentu dan paham artinya. Pengecualian dialog: bentuk di atas level yang
   merupakan ciri karakter boleh dipertahankan — lihat "Pengecualian suara
   karakter di dialog" (Langkah 2). Daftar pola yang wajib dihapus per level ada
   di `references/level-n5.md` (target N5), `humanizer-jepang` (target N4),
   `references/level-n3.md` (target N3), `references/level-n2-n1.md`
   (target N2/N1), dan dideteksi otomatis oleh `scripts/metrik.py --level`
   atau `jlpt-check --level`.
3. **Hanya kosakata dan kanji pada atau di bawah level target.** Cek
   dengan data yang dibundel: `data/vocab-n5-min.csv` dan
   `data/vocab-n4-min.csv` (cari katanya di file itu, atau pakai alat
   MCP `vocab_level`), dan peta pelajaran Minna di
   `references/minna-lesson-map.md`. Kalau sebuah kata tidak ada di
   daftar level target, ganti dengan kata selevel yang maknanya paling
   dekat, atau jelaskan dengan kalimat pada level target. **Catatan
   jujur:** tidak ada di daftar bukan berarti pasti di atas level —
   daftar JLPT tidak mencakup semua kata umum (misalnya 剣 tidak ada di
   daftar N5–N1 mana pun, padahal kata umum). Kalau kata tidak ketemu di
   daftar, periksa peta Minna dulu; kalau tetap tidak ketemu, laporkan
   sebagai poin konfirmasi, jangan langsung menghakimi.
4. **Kosakata topik/cerita boleh di atas level — tata bahasa tidak.**
   Kata yang memang nama benda, tempat, tokoh, atau istilah cerita
   (misalnya 任務, 兵士, 転送門, モンスター, 王妃 di naskah kamishibai)
   boleh dipertahankan walaupun di atas level, karena guru menerima
   kosakata cerita. Yang wajib turun ke level target adalah **pola tata
   bahasa** dan kata kerja/kata sifat umum. Kalau ragu, laporkan sebagai
   poin konfirmasi, jangan diam-diam mengganti nama atau istilah cerita.
5. **Jangan menaikkan level demi gaya.** Kalimat yang "terdengar lebih
   pintar" dengan pola di atas level adalah kegagalan, bukan keberhasilan.
6. **Tulis ulang, jangan memangkas.** Substansi dipertahankan, yang diubah
   adalah cara menyampaikannya.
7. **Suara penulis menang atas skor.** Metrik di `scripts/metrik.py`
   (atau `jlpt-check`) adalah diagnostik, bukan vonis. Kalau sebuah
   kalimat terasa benar sebagai tulisan level target tetapi metrik
   menandainya, kalimat itu tetap dipertahankan dan penyimpangannya
   dicatat.

## Cara memeriksa level sebuah kata

Semua cara di bawah ini offline, memakai data yang dibundel:

1. **Alat MCP `vocab_level` (paling cepat):** kirim katanya ke server
   MCP; alat ini mencari di indeks kosakata gabungan
   `data/vocab-combined-index.csv` (14.995 kata unik, 6 sumber) dan
   menjawab levelnya (N5–N1, atau "tidak ada di daftar").
2. **Cari langsung di CSV:** `grep "^剣," data/vocab-combined-index.csv`
   — kalau tidak ada di sana, kata itu di atas level atau tidak ada di
   daftar JLPT. Kolom level di indeks gabungan: `level_bluskyo`,
   `level_elzup`, `level_kaiwa`. Alternatif: `data/vocab-n5-min.csv`
   dan `data/vocab-n4-min.csv` (format tiap baris:
   `expression,reading,meaning,tags`; tags berisi levelnya, misalnya
   `JLPT JLPT_4 JLPT_5 JLPT_N5`).
3. **Peta pelajaran Minna:** `references/minna-lesson-map.md` — kata
   Minna punya nomor bab (Shokyū I bab 1–25 ≈ N5, Shokyū II bab 26–50
   ≈ N4). Kalau kata itu ada di bab yang sudah dipelajari user, kata
   itu selevel — walaupun tidak ada di daftar JLPT.
4. **Kalau kata tidak ketemu di mana pun:** jangan langsung menghakimi.
   Periksa dulu apakah itu kosakata topik/cerita (aturan 4), kata
   serapan, atau nama. Kalau masih ragu, laporkan sebagai poin
   konfirmasi.

## Cara memeriksa level sebuah pola tata bahasa

1. **Daftar di skill ini:** `references/level-n5.md`,
   `references/level-n3.md`, `references/level-n2-n1.md`, dan daftar N4
   lengkap di `humanizer-jepang/references/jlpt-n4-grammar.md`.
2. **Deteksi otomatis:** `scripts/metrik.py --level <TARGET>` atau
   `jlpt-check --level <TARGET>` — keduanya memakai daftar pola yang
   sama dan memberi jumlah temuan yang sama.
3. **Urutan prioritas (satu-satunya):** (1) putusan tabel per-sumber di
   `references/level-per-source.md` (kolom "putusan bundle") — kalau
   polanya ada di tabel, pakai itu; (2) kalau tidak ada di tabel,
   Bunpro (aturan bundle: ikut Bunpro); (3) kalau Bunpro tidak ada
   atau belum dicek, level tersulit dari sumber yang ada. Jangan tebak
   level dan jangan karang nomor lesson. Nomor pelajaran jpnotes
   (N5: 0–17, N4: 18–34, N3: 35–58, N2: 59–75, N1: 76–92) HANYA
   sumber pendukung: level jpnotes adalah level PELAJARAN, bukan per
   pola (lihat tabel per-sumber untuk caveat-nya).

**Catatan jujur — batas level berbeda antar sumber, dan putusannya ada
di tabel per-sumber.** Minna no Nihongo, Shin Kanzen Master, hanabira, dan
jpnotes tidak selalu sepakat. Putusan bundle (tabel per-sumber di
`references/level-per-source.md`): 〜ざるを得ない dan 〜かねる adalah N2
(Bunpro); 〜かねない N2; 〜をめぐって N2; 〜や否や N1; 〜ずにはいられない
N3; 〜てたまらない N2; 〜てしかたがない N2; 〜べし N1; 〜なければならない
N5; 〜ものだ N3; 〜べきだ N3 (terverifikasi); 〜てはいけない N5 (dihapus
dari daftar flag); 〜なくてもいい N4 (putusan: ikut Bunpro). Bentuk
ん-negation (させん) dan ねえ-contraction (さねえ) adalah "lisan/slang,
di luar JLPT"; bentuk ぬ klasik (させぬ) dicatat N2 (Bunpro N2 melalui point ぬ,
terverifikasi 29 Nov 2026). よくも bukan pola — itu kosakata, tidak dideteksi.
Kalau sebuah pola berada di perbatasan, sebutkan itu saat melapor —
jangan berpura-pura batasnya pasti.

## Langkah kerja

### Langkah 1 — Tentukan level target dan baca teks sumber

Tanyakan level target kalau belum diketahui (default N4). Baca seluruh
teks (Jepang hasil terjemahan, atau teks Indonesia/Inggris yang mau
diterjemahkan). Catat topik, pembaca, dan apakah ini terjemahan atau
tulisan bebas. Jalankan `scripts/metrik.py --level <TARGET>` (atau
`jlpt-check --level <TARGET>`, atau alat MCP `check_text`) pada teks
Jepang yang sudah ada untuk melihat penanda levelnya. Tentukan juga
jenis teksnya — narasi atau dialog — karena dialog boleh memakai suara
tokoh yang kasar dan ciri karakter yang disetujui user (lihat "Pengecualian
suara karakter di dialog", Langkah 2, dan flowchart, `docs/flowchart.md`).

### Langkah 2 — Turunkan level tata bahasa

Ganti setiap pola di atas level target dengan padanan pada level target.
Daftar padanan per level:

- **Target N5:** hapus semua pola N4 (daftar di
  `references/level-n5.md` — misalnya 〜かもしれない → 〜と思います,
  〜てしまう → hapus, pakai bentuk lampau biasa 〜ました, 〜ておく →
  dihapus dan kalimat ditulis ulang).
  N5 hanya memakai bentuk dasar: です/ます, bentuk て (てください,
  てもいいです, てはいけません, ています), 〜たい, 〜ましょう,
  〜ませんか, dan partikel dasar.
- **Target N4:** pakai Langkah 2 `humanizer-jepang` (daftar padanan
  lengkap di sana).
- **Target N3:** pola N3 diizinkan; yang dihapus hanya pola N2 ke atas
  (daftar di `references/level-n2-n1.md` — misalnya 〜にもかかわらず →
  〜のに/〜けど, 〜ざるを得ない (N2) → 〜なければならない (N5)).
- **Target N2:** pola N2 diizinkan; yang dihapus hanya pola N1 dan
  bentuk kuno (daftar di `references/level-n2-n1.md`).
- **Target N1:** hampir semua pola JLPT diizinkan; yang dihapus hanya
  bentuk kuno/non-JLPT (〜ざる telanjang, 〜まじ). Aturan slang di bawah
  berlaku di semua level.

Kalau tidak ada padanan selevel yang pas, pecah menjadi dua kalimat
pendek pada level target.

**Aturan slang (berlaku di semua level):** di DIALOG, lisan/slang
(〜させん, 〜さねえ) DIPERTAHANKAN dan dilaporkan sebagai "lisan/slang,
di luar JLPT" — bukan temuan LEVEL; di narasi dan laporan, slang
ditandai. Detektor tidak bisa membedakan dialog dan narasi, jadi
klasifikasikan tiap hit slang dari konteksnya (metrik tetap
menghitungnya).

**Pengecualian suara karakter di dialog (berlaku di semua level):** di DIALOG, bentuk tata bahasa di atas level target boleh DIPERTAHANKAN bila itu ciri karakter tokoh — bukan karena lupa menurunkan level. Syaratnya tiga: (1) bentuk itu muncul di dialog (ucapan tokoh), bukan di narasi; (2) user menyetujuinya secara eksplisit — tanyakan dulu, atau pakai keputusan user yang sudah tercatat untuk naskah itu; (3) tiap bentuk dicatat sebagai "sengaja dipertahankan" beserta lokasinya — jangan dilaporkan sebagai 0 temuan yang dipaksakan. Contoh bentuk yang dipertahankan (kamishibai v2): 6 temuan pola detector sengaja dipertahankan di dialog (〜ものだ 1x, 〜こそ 2x, 〜させん 1x, 〜さねえ 2x; kedua 〜さねえ berbentuk 逃がさねえぞ), ditambah kosakata cerita yang ikut dipertahankan sebagai suara karakter: さすが, 全力, 勝負, 私の勝ちね, 資格. Yang TIDAK dicakup pengecualian ini: pola di atas level target di narasi tetap diperbaiki; kosakata umum di atas level target di dialog tetap diturunkan, kecuali itu kosakata cerita (aturan 4) atau bagian dari suara karakter yang sudah disetujui. Detektor tidak bisa membedakan dialog dan narasi, jadi klasifikasikan tiap hit dari konteksnya (metrik tetap menghitungnya).

### Langkah 3 — Turunkan level kosakata dan kanji

- Kata di atas level diganti kata selevel (cek di CSV yang dibundel
  atau lewat alat MCP `vocab_level`; kalau tidak ketemu, cek peta
  Minna). Kanji di atas level ditulis hiragana. Kata yang biasa ditulis
  hiragana (ほとんど, ぜひ, たくさん, すこし, いろいろ, もちろん,
  たぶん) JANGAN ditulis dalam kanji — berlaku di semua level.
- Kata serapan (katakana) yang tidak umum di level target diganti kata
  Jepang yang dikenal, kecuali nama produk/istilah yang memang tidak ada
  padanannya.
- Kosakata topik/cerita boleh dipertahankan di atas level (aturan 4).

### Langkah 4 — Perbaiki ritme dan tell AI

Berlaku di **semua level**. Katalog lengkap ada di
`humanizer-jepang/references/ai-tells-jepang.md`. Yang paling sering
muncul dan wajib diperiksa:

1. **私は yang berlebihan.** Hapus 私は kecuali untuk kontras atau
   penekanan.
2. **です/ます yang monoton.** Di teks です/ます, variasikan akhir kalimat
   dengan 〜ますね / 〜ですよ / 〜と思います / 〜でしょう. Akhiran bentuk
   biasa (ね, よ, かな, 〜と思う saja) HANYA untuk dialog atau teks santai —
   jangan dipakai di teks です/ます. Campur bentuk biasa secukupnya hanya
   di klausa tengah.
3. **Kata penghubung formal di setiap awal kalimat.** さらに, そのため,
   したがって, つまり, また — ganti dengan でも, それから, だから,
   それで, atau hapus. Maksimal satu penghubung formal per paragraf.
4. **Nominalisasi こと/もの yang menumpuk.** Ganti dengan kata kerja
   langsung.
5. **Kalimat panjang yang seimbang sempurna.** Pecah kalimat di atas
   sekitar 60 karakter menjadi dua kalimat. Sisipkan kalimat pendek
   (di bawah 15 karakter) sebagai jeda.
6. **Keigo yang berlebihan.** Hanya kalau situasi memang formal.
7. **Terjemahan harfiah (kalke).** Periksa setiap kalimat: apakah orang
   Jepang pada level ini akan mengatakannya seperti ini?

**Catatan ritme (CV) pada teks pembelajar.** Metrik ritme (CV) didokumentasikan lengkap di `humanizer-jepang/SKILL.md` bagian Metrik — ringkasnya: CV rendah pada teks pembelajar berkalimat pendek itu struktural, bukan otomatis tanda AI (contoh terukur: kamishibai v4, 360 kalimat, CV 0,51–0,52 → 0,59 setelah 22 gabungan kalimat, masih di bawah ambang bagus 0,70). Perbaiki ritme teks seperti itu dengan menggabungkan kalimat pendek yang berdekatan (～て/～が/～ので), bukan dengan memaksakan angka.

### Langkah 5 — Baca ulang sebagai pembelajar level target

Baca hasil akhir dan tanyakan per kalimat: "Apakah saya (level target)
akan menulis kalimat ini seperti ini?" Kalau tidak — karena polanya belum
dipelajari, katanya belum dikenal, atau kanjinya belum dihafal — tulis
ulang sampai jawabannya ya. Periksa juga: apakah ada informasi yang
hilang? Apakah ada angka/nama yang berubah? Kalau naskah punya versi
romaji, lanjut ke Langkah 7 setelah Langkah 6.

### Langkah 6 — Ukur dan laporkan (verifikasi ulang wajib)

Jalankan `scripts/metrik.py --level <TARGET>` (atau `jlpt-check
--level <TARGET>`) pada hasil akhir. Laporkan: jumlah pola di atas level
target (yang harus 0, setelah hit slang di dialog dan temuan suara karakter yang sengaja dipertahankan dikeluarkan dan
dilaporkan terpisah), rasio kanji, rata-rata dan simpangan baku panjang
kalimat, jumlah 私は per 1000 karakter, dan penghubung formal per
paragraf. Kalau ada penyimpangan dari ambang diagnostik, jelaskan
sebabnya per kasus — jangan memaksakan angka dengan merusak kalimat.
Kalau temuan masih di atas 0, kembali ke Langkah 2 (lihat flowchart).
Maksimal 3 putaran tanpa bertanya ke user. Kalau naskah punya versi
romaji, sinkronkan (Langkah 7).

### Langkah 7 — Sinkronisasi romaji (naskah dua versi)

Berlaku kalau naskah punya dua versi: kanji (+ furigana) dan romaji — misalnya naskah kamishibai. **Setiap perubahan teks Jepang wajib diikuti perubahan romaji yang sama.** Romaji yang tidak ikut berubah adalah miss-translate: pembaca romaji membaca kalimat yang berbeda dari pembaca kanji.

1. **Ubah versi kanji dulu sampai final** (Langkah 2–6), baru sinkronkan romajinya — jangan kerjakan keduanya bergantian, nanti ada perubahan yang terlewat.
2. **Terapkan perubahan yang sama ke romaji.** Kalimat yang digabung, dihapus, atau diubah di kanji harus digabung, dihapus, atau diubah juga di romaji — termasuk pengulangan yang dihapus dan kalimat yang dipindah.
3. **Normalisasi ejaan romaji.** Satu kata ditulis dengan satu ejaan di seluruh naskah — samakan dengan ejaan yang sudah ada di naskah. Sokuon っ ditulis sebagai konsonan ganda (konsonan berikutnya digandakan), bukan huruf っ yang tertinggal.
4. **Verifikasi mekanis: cek hitungan kata per adegan.** Untuk kata kunci cerita, hitung kemunculannya di versi kanji dan di versi romaji, per adegan, lalu bandingkan — angkanya harus sama. Contoh kata kunci dari kamishibai v4: 将軍/shougun 21=21, 御台所/midaidokoro 1=1, 兵士/heishi 20=20, 剣/ken 25=25. Kalau hitungannya tidak sama, ada kalimat yang berubah di satu versi saja — cari kalimatnya dan perbaiki.
5. **Baca ulang romaji per adegan** setelah sinkronisasi. Cek hitungan kata adalah verifikasi, bukan pengganti membaca — ejaan yang salah tetap bisa lolos hitungan kata.

## Alur belajar (pola learnbot, data dibundel)

Skill ini memakai alur belajar learnbot-mcp — bukan servernya, hanya
polanya (learnbot butuh Ollama dan server MCP sendiri; skill ini tidak
memasang apa pun dan tidak membuka apa pun):

1. **Cek** — periksa level teks dengan `metrik.py --level` (atau
   `jlpt-check`, atau alat MCP `check_text`) — Langkah 1.
2. **Tulis ulang** — turunkan ke level target (Langkah 2–4).
3. **Latih** — buat kuis dari pola yang tadi salah, memakai **data yang
   dibundel**: 5 soal per pola (pilihan ganda gaya JLPT + satu soal
   isian); soal kosakata dibuat dari indeks kosakata gabungan
   `data/vocab-combined-index.csv` (14.995 kata unik) atau dari
   `data/vocab-n5-min.csv` / `data/vocab-n4-min.csv` (kata → bacaan/arti,
   atau arti → kata);
   soal tata bahasa dibuat dari daftar pola di `references/`. Ulang
   dengan jeda (spaced repetition): hari yang sama, besok, 3 hari
   lagi, seminggu lagi. Untuk latihan membaca: minta teks bacaan
   selevel (100–200 kata, dengan furigana dan daftar kosakata + soal
   pemahaman) — daftar kosakatanya diambil dari CSV yang dibundel.
4. **Produksi** — tulis 5–10 kalimat bebas memakai pola yang baru
   dipelajari, lalu periksa lagi dengan Langkah 1. JLPT hanya menguji
   membaca dan mendengarkan; kemampuan menulis dan berbicara hanya
   terbentuk lewat produksi aktif, bukan lewat mengenali jawaban benar.

## Menerima teks yang sudah dibuat model lain

Kalau user membawa terjemahan yang sudah dibuat model lain (Gemini,
ChatGPT, DeepL, atau apa pun):

1. Jalankan `scripts/metrik.py --level <TARGET>` (atau `jlpt-check`,
   atau alat MCP `check_text`) pada teks itu dan catat semua temuan
   (pola di atas level, kata di atas level, rasio kanji, 私は,
   penghubung).
2. Tandai setiap temuan dengan lokasinya (kalimat ke berapa) dan usulkan
   ganti selevelnya. Jangan langsung menimpa teksnya.
3. Periksa juga kesalahan substansi: model lain sering menambahkan
   informasi yang tidak ada di sumber, atau menerjemahkan istilah dengan
   cara yang salah. Semua itu dilaporkan sebagai poin konfirmasi, bukan
   diam-diam diperbaiki.
4. Setelah user menyetujui daftar perbaikan, terapkan Langkah 2–6.

## Contoh

### Contoh 1 — Naskah kamishibai (target N4)

Teks sumber (scene 20, pola N3):

> 努力しているからこそ、みんなにほめられる価値があるんだ。自分の力を信じて、ほめられるべきだよ。

Masalah: 〜からこそ (N3) dan 〜べきだ (N3, sekali di kutipan ini).

Sesudah (N4):

> がんばっているから、みんなにほめられるよ。自分の力を信じて、ほめられるといいね。

Yang berubah: 〜からこそ → 〜から; 〜べきだ → 〜といい (saran N4);
〜価値がある (kosakata, bukan pola) → dihapus, maknanya sudah ada di "みんなにほめられる".

### Contoh 2 — Target N5 (paling ketat)

Sebelum (N4):

> 雨が降るかもしれません。傘を持っていったほうがいいですよ。

Sesudah (N5):

> 雨が降ると思います。傘を持っていってください。

Yang berubah: 〜かもしれない (N4) → 〜と思います; 〜ほうがいい (N4) →
〜てください (N5). Makna saran melemah sedikit — itu harga yang harus
dibayar untuk tetap di N5, dan harus disebutkan ke user.

### Contoh 3 — Target N3 (pola N3 diizinkan)

Sebelum (N2, scene 21 kamishibai, dengan satu kalimat tambahan):

> よくも私を騙してくれたものだ。次の王にはさせん。今はお前を生かしておかざるを得ない。

Sesudah (N3):

> よくも私を騙してくれたものだ。次の王にはさせん。今はお前を生かしておかなければならない。

Yang berubah: hanya 〜ざるを得ない (N2) → 〜なければならない (N5,
diizinkan di N3). Yang dipertahankan: 〜ものだ (N3, diizinkan di N3);
よくも (kosakata, bukan pola — tidak dideteksi); させん (dialog —
lisan/slang, di luar JLPT — dipertahankan dan dilaporkan sebagai slang,
bukan temuan LEVEL; lihat aturan slang di atas, berlaku di semua level).
Kalau targetnya N4, 〜ものだ di dialog ini hanya boleh dipertahankan lewat
pengecualian suara karakter (dengan persetujuan user) — lihat Langkah 2.

## Metrik

`scripts/metrik.py --level <N5|N4|N3|N2|N1>` (atau `jlpt-check --level
<N5|N4|N3|N2|N1>`, hasil identik) mengukur, tanpa ambang keras
(diagnostik, bukan vonis):

- Jumlah dan daftar pola di atas level target (target: 0).
- Rasio kanji (karakter kanji / total karakter kana+kanji).
- Panjang kalimat: rata-rata, simpangan baku, % kalimat panjang
  (>60 karakter), % kalimat pendek (<15 karakter).
- Jumlah 私は per 1000 karakter.
- Jumlah penghubung formal (さらに, そのため, したがって, つまり, また)
  per paragraf.
- Jumlah partikel akhir kalimat (ね, よ, かな, さ, な).

Pakai:

```
python3 scripts/metrik.py --level N4 berkas.txt
python3 scripts/metrik.py --level N5 berkas.txt
cat teks.txt | python3 scripts/metrik.py --level N3 -
./tools/jlpt-check-rs/target/release/jlpt-check --level N4 berkas.txt
```

Default level: N4. Semua ambang di skrip adalah diagnostik tanpa ambang
lolos/gagal. Kalibrasi ambang dari teks pembelajar sungguhan adalah
pekerjaan lanjutan; sampai ada korpus itu, skrip hanya melaporkan angka
dan temuan, dan keputusan akhir ada di tangan pembaca.

## Kesalahan umum — JANGAN lakukan ini

Daftar ini dibaca SEBELUM mengerjakan tugas. Setiap butir di sini
adalah kesalahan yang pernah (atau hampir) terjadi:

- **Jangan tandai こちらこそ.** Itu frasa sapaan tetap (whitelist) —
  bukan pola N3, bukan N5. `metrik.py` sudah mengecualikannya; jangan
  menandainya secara manual.
- **Jangan tandai もの sebagai kata benda biasa.** Hanya
  ものだ / ものです / もんだ / たものだ yang ditandai. 食べるもの
  (nomina biasa) TIDAK ditandai. Hati-hati juga: 本物だ (ほんものだ)
  dan 問題 (もんだい) bukan pola — skrip sudah mengecualikan keduanya.
- **Jangan campur かねる dengan かねない.** かねる = "tidak bisa"
  (N2); かねない = "bisa jadi buruk" (N2). Artinya BERLAWANAN — salah
  satu huruf mengubah makna kalimat menjadi kebalikannya.
- **Jangan tandai てはいけない di level N5.** Itu N5 (Bunpro 67;
  jpnotes pelajaran 05) — bentuk て dasar yang diizinkan. Sudah dihapus
  dari daftar flag.
- **Jangan perlakukan よくも sebagai pola grammar.** Itu kosakata /
  adverbia (Bunpro vocab 善くも), bukan pola tata bahasa — tidak
  dideteksi skrip, jangan ditandai manual.
- **Jangan tebak level — cek di tabel per-sumber/data.**
  `references/level-per-source.md` (dan CSV-nya) adalah penentu; kalau
  polanya tidak ada di sana, laporkan sebagai poin konfirmasi.
- **Jangan karang nomor lesson.** Nomor pelajaran jpnotes (dan nomor
  grammar-point Bunpro) hanya ditulis kalau benar-benar tercantum di
  tabel per-sumber; kalau belum terverifikasi, tulis `?` / "belum
  terverifikasi" — jangan isi dengan tebakan.
- **Jangan ubah makna/angka/nama saat menulis ulang.** Empat janji
  humanizer: jangan ubah makna, jangan tambah informasi, jaga genre,
  jangan over-koreksi. Angka, nama orang/tempat, tanggal, dan kondisi
  (negasi, kewajiban, tanggung jawab) tidak boleh berubah satu huruf
  pun tanpa persetujuan user.

## Sumber dan rujukan

Ringkasan singkat; daftar lengkap dengan lisensi dan asal-usul data ada
di `references/sources.md` (satu-satunya berkas yang boleh memuat URL —
sebagai sitasi, bukan langkah kerja):

- **Kosakata dan kanji N5–N4 (dibundel):** `data/vocab-n5-min.csv`
  dan `data/vocab-n4-min.csv` — data dari elzup/jlpt-word-list
  (tanos), lisensi MIT.
- **Peta pelajaran Minna:** `references/minna-lesson-map.md` —
  data dari MinnaNoDS (Minna no Nihongo Shokyū I & II).
- **Tata bahasa N5–N1:** daftar pola di `references/` (level-n5,
  level-n3, level-n2-n1) dan `humanizer-jepang` — disusun dari
  hanabira dan jpnotes (553 poin, sumber pendukung: level pelajaran,
  bukan per pola; penentu kalau sumber berbeda: Bunpro, lihat
  `references/level-per-source.md`).
- **Indeks kosakata gabungan (dibundel):** `data/vocab-combined-index.csv`
  — 14.995 kata unik dari 6 sumber (dedup); dipakai alat MCP
  `vocab_level`.
- **Indeks tata bahasa gabungan (dibundel):**
  `data/grammar/grammar-index-combined.csv` — 993 pola dengan kolom
  `level_bundle` (level final); putusan per pola di
  `data/level-per-source.csv`.
- **Alur belajar:** pola learnbot-mcp (cek → tulis ulang → latih →
  produksi) — diadopsi polanya saja, bukan servernya.
- **Skill pendamping:** `humanizer-jepang` — versi N4 yang mendalam
  (daftar tata bahasa N4 lengkap, katalog tell AI, contoh).

**Yang TIDAK dipakai — dan alasannya:** alat humanizer GitHub
(fromleda/text-humanizer, anasu1/text-humanizer, lynote-ai/humanize-text)
butuh API key DeepSeek (berbayar), tidak mengkalibrasi level JLPT, dan
hasilnya tidak bisa dipertanggungjawabkan sebagai tulisan pembelajar.
Reikun, learnbot-mcp, hifumi, kaiwa.live, dlut-nihongo-quiz, dan noken
**tidak diinstal dan tidak dipakai sebagai langkah kerja** — tidak ada
situs yang dibuka, tidak ada aplikasi yang direkomendasikan. Yang ada di
paket ini hanyalah skill, alat (skrip + CLI Rust + server MCP), data,
dan dokumen. Lihat `references/sources.md` untuk catatan asal-usul
mereka sebagai data.

## Riwayat versi

- **2.0.3 (29 November 2026): deteksi kata CSV + bank on-kun + silabus Minna + port Rust.** Detektor kata kini membaca `data/vocab-combined-index.csv` (5.638 kata flag: ≥2 dari 3 sumber, semua level ≥N3, veto Minna, agregasi per kata) + filter baris furigana (`_ratakan_teks`, `_baris_furigana`); kamishibai N4 19 → 231; guard 〜なり aturan 〜く (§2.2); pengecualian pemisah ごめんなさい; `_CSV_WORD_KNOWN` 8 entri. Silabus tata bahasa Minna Bab 18 + 26–50 (93 pola); bank soal on-kun 24 soal + buku-salah 3 entri (total bank soal 22.895); sinkronisasi romaji Langkah 7; pengecualian suara karakter (§2.6); dokumentasi CV (§2.7). Port Rust `jlpt-check` paritas penuh dengan Python (golden diregenerasi: kamishibai N4 19 → 231); MCP `analyze`/`check_text` kini meneruskan teks mentah seperti CLI (analyze() meratakan sendiri untuk temuan) — semua metrik MCP = CLI (perbaikan B2, fix1). Harapan FP/routing diperbarui dari output terukur (sebelumnya 48/58 + 28/30, kini 58/58 + 30/30 — 12 kegagalan adalah kata sah di atas N4, bukan cacat). Perbaikan pasca-validasi Opus (fix1–fix2): silabus — ことができる pindah ke Bab 18, contoh V-ないようにする Bab 36 diganti, arti utama V-てきます Bab 43 diganti menjadi 'pergi lalu kembali' (fix2, menggantikan catatan dua arti dari fix1); CSV 賛成 baris 13112 diperbaiki (mojibake → さんせい, dikunci tes F-A-6); penjelasan bank on-kun ok-te-004/ok-te-008 dan buku-salah diperbaiki (bacaan khusus 上手/手伝う; klaim 'seperti JLPT asli' dihapus). String versi output metrik.py sengaja dibekukan di 2.0.1 (kontrak golden).
- **2.0.1 (29 November 2026): cek Bunpro + perbaikan detektor.** Semua 24
  pola yang kolom Bunpro-nya "?" dicek satu persatu (16 nilai terisi, 8 tetap
  "?" — lihat `docs/bunpro-checks-v201.md`); 16 pola N2 via "level tersulit"
  dicek Bunpro (わけだ dan とは限らない pindah ke N3); 3 putusan diperbaiki
  atas bukti Bunpro terverifikasi (てしかたがない/てしょうがない N3→N2,
  なければならない N5→N4, おかげで N4→N3); guard ばかり diperluas
  (てばかりいる/います/いた/いました/いて/いない/いれば/てばかりで ikut ditandai); guard たら diperluas (でたらめ
  tidak lagi ditandai palsu); entri batang てしかたが/てしょうが ditambahkan
  (bentuk sopan てしかたがありません/てしょうがありません kini ditandai).
  **Perbaikan fix2 (Opus T1):** なければならない kembali N4 → N5 (Minna I
  Bab 17 + mayoritas N5 6 vs 2) — entri N4 dihapus, baris padanan di
  `level-n5.md` dihapus, pengecualian bundle-vs-hardest 27 → 29 (bersama T4).
- **2.0.0 (28 November 2026): semua data dibundel + level final.**
  Indeks kosakata gabungan 14.995 kata unik, indeks tata bahasa
  gabungan 993 pola dengan kolom `level_bundle`, data Minna penuh,
  bank soal jpnotes 19.382 + DLUT 3.489, pelajaran jpnotes 93 berkas;
  level batas diputuskan (Bunpro penentu kalau sumber berbeda,
  per-sumber di `jlpt/data/level-per-source.csv`); taksonomi
  naturalness geonwoo + routing P1/P2/P3 + tool MCP `analyze`;
  self-test agent lolos.
- 1.1.0 (28 November 2026): **nol redirect, tanpa aplikasi.** Semua
  pengecekan memakai alat dan data yang dibundel (CSV kosakata N5/N4,
  peta pelajaran Minna, CLI Rust `jlpt-check`, server MCP); semua
  langkah yang membuka situs web dan semua rekomendasi aplikasi
  dihapus; flowchart lengkap di `docs/flowchart.md` (versi ringkas di
  SKILL.md ini); pola batas level yang diperdebatkan ditandai NOTE di
  kode dan menunggu putusan bundle.
- 1.0.0 (28 November 2026): rilis awal. Parameter level N5–N1 (default
  N4); lembar per level; daftar sumber lengkap (Bluskyo, topik jlpt-n5,
  Reikun, jpnotes, hanabira, learnbot); `scripts/metrik.py` v1.0
  (diagnostik level-aware, tanpa ambang). Dibangun di atas `humanizer-jepang` v1.0.0.
