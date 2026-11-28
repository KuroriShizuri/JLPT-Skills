# Level per Sumber — Tabel Putusan Bundle

**Aturan bundle: ikut Bunpro, kecuali dicatat lain.** Tabel ini mencatat
dari mana tiap putusan level berasal, supaya tidak ada level yang ditebak.
Putusan bundle diterapkan di `scripts/metrik.py`,
`tools/jlpt-check-rs/src/main.rs`, dan lembar per level
(`references/level-n5.md`, `level-n3.md`, `level-n2-n1.md`).

Legenda: `?` = belum dicek; `–` = dicek, tidak ada entri di sumber itu.

## Sumber

- **Bunpro:** nomor grammar-point tercantum kalau diketahui dari sumbernya.
  Satu-satunya yang dicek ulang lewat pencarian web: べきだ → N3 (judul
  halaman "べき (JLPT N3) | Bunpro", 28 Nov 2026; nomor grammar-point
  tidak tercantum di halaman).
- **JLPTsensei:** hanya diisi kalau ada sumber yang menyebutkannya.
- **jpnotes:** indeks staged `~/workspace/jlpt-scrape/jpnotes/` — 93
  pelajaran, 553 poin (jumlah dari `index.json`; bukan 510 — angka 510
  di brief awal tidak cocok dengan indeks staged). **Caveat penting:
  level jpnotes adalah level PELAJARAN, bukan per pola.** `index.json`
  tidak punya metadata level per pola (`grammar_points` hanya berisi
  `{number, zh, en}`; yang ada hanya `"level"` per pelajaran). Karena
  itu jpnotes adalah sumber pendukung, bukan penentu.
- **hanabira:** indeks staged `~/workspace/jlpt-scrape/hanabira/
  grammar_index.csv` — 828 poin (N5 136, N4 124, N3 132, N2 191,
  N1 245). Nomor `#` adalah `index_in_level`.

## Temuan verifikasi dari berkas pelajaran jpnotes (28 Nov 2026)

- **Lesson 26 (N4, わけだ・ものだ):** ものだ adalah pola MANDIRI di
  sini — §3 penuh (seruan / nostalgia / keharusan, 15 contoh, latihan
  C khusus ものだ) — bukan sekadar perbandingan わけだ. §4 (わけだ vs
  ものだ) adalah tambahan. Jadi jpnotes N4 untuk ものだ adalah
  dissent yang sungguhan, bukan artefak penamaan pelajaran.
- **Lesson 44 (N3, ようとする・ざるを得ない):** ざるを得ない adalah
  pola mandiri (§3: konjugasi, makna, contoh, perbandingan) — bukan
  sekadar disebut. TAPI pendahuluan pelajaran itu sendiri menulis
  (zh/en): 「ざるを得ない」「かねる」「かねない」在多数资料里列为 N2
  语法 — "listed as N2 grammar in most references, so at N3 aim to
  recognize them". Jadi penempatan N3 jpnotes untuk ketiganya adalah
  artefak urutan pelajaran, dan isi pelajaran itu sendiri mendukung
  putusan N2 untuk ざるを得ない, かねる, dan かねない.
- **Lesson 05 (N5):** てはいけない sebagai poin mandiri (§4).
  **Lesson 06 (N5):** なくてもいい sebagai poin mandiri (§3).
  **Lesson 40 (N3):** さえ〜ば sebagai poin mandiri.
  **Lesson 52 (N3):** こそ. **Lesson 53 (N3):** ずにはいられない.
  **Lesson 56 (N3):** べきだ + ものだ. **Lesson 57 (N3):**
  てたまらない. **Lesson 67 (N2):** をめぐって. **Lesson 76 (N1):**
  や否や. **Tidak ada** di pelajaran jpnotes mana pun: よくも,
  させん/さねえ/させぬ, こちらこそ, てこそ, こそすれ.

## Tabel

| pola | Bunpro | JLPTsensei | jpnotes | hanabira | putusan bundle | catatan |
|---|---|---|---|---|---|---|
| ざるを得ない | N2 (#397) | ? | N3 (lesson 44) | N2 (#64; +N1 #117 dup) | N2 | Lesson 44 sendiri mengakui N2 di mayoritas referensi (N3 hanya untuk pengenalan); di --level N3 ditandai dengan catatan "sumber berbeda", bukan hard error. |
| かねる | N2 | ? | N3 (lesson 44) | N2 (#48) | N2 | Lesson 44 mengakui N2 di mayoritas referensi. Bedakan dari かねない (lawan arti). |
| かねない | ? | ? | N3 (lesson 44) | N2 (#47) | N2 | Lawan arti かねる ("bisa jadi buruk"). Lesson 44 mengakui N2 di mayoritas referensi; putusan bundle N2 (hanabira N2; jpnotes N3 berbeda). |
| をめぐって | N2 (#690) | ? | N2 (lesson 67) | N2 (#32) | N2 | Semua sumber sepakat N2. |
| や否や | N1 (#864) | ? | N1 (lesson 76) | N1 (#174) | N1 | Semua sumber sepakat N1. |
| ずにはいられない | N3 (#315) | ? | N3 (lesson 53) | N2 (#65) | N3 | hanabira N2 satu-satunya yang berbeda; Bunpro + jpnotes sepakat N3. |
| てはいけない | N5 (#67) | ? | N5 (lesson 05) | N4 (#95) | N5 | Dihapus dari daftar flag N4. hanabira N4 satu-satunya yang berbeda. |
| なくてもいい | N4 (#171) | ? | N5 (lesson 06) | N4 (#107) | N4 | Putusan tim: ikut Bunpro. Validasi 1 bilang N5; jpnotes N5. Konsekuensi: ditandai di --level N5, tidak di N4+. |
| なければならない | ? | N5 | N5 | N4 | N5 | jpnotes N5; Minna bab 17 (Shokyū I); JLPTsensei N5; hanabira N4 berbeda. Putusan bundle N5. |
| ようとする | N3 (#267) | N3 | N3 (lesson 44) | – | N3 | Varian volitional+と+verba lain (強くなろうと努力した, tanpa する) ikut terdeteksi — belum terverifikasi. |
| てたまらない | N2 | N2 | N3 (lesson 57) | N2 (sbg でたまらない #84) | N2 | Dipindah dari N3. jpnotes N3 satu-satunya yang berbeda. Bentuk sopan てたまりません ikut terdeteksi via entri てたまり. |
| さえ | N3 | ? | N3 (lesson 40, sbg さえ〜ば) | N3 (#22) | N3 | — |
| さえ〜ば | ? | ? | N3 (lesson 40) | N2 (#63) | N3 | Dicocokkan dulu (entri regex terpisah) supaya penjelasannya benar; hanabira N2 berbeda. |
| こそ | N3 | N3 | N3 (lesson 52) | N3 (#14) | N3 | Semua sumber sepakat N3. |
| てこそ | ? | ? | ? | N2 (#82; +N1 #132 dup) | N2 | Turunan こそ. |
| こそすれ | ? | ? | ? | N1 (#25; #115) | N1 | Turunan こそ (bentuk こそすれ〜ない). |
| こちらこそ | ? | ? | ? | – | whitelist | Frasa sapaan; TIDAK ditandai. Bukan N5 — satu kamus bilang N2, belum terverifikasi. |
| よくも | vocab (善くも, bukan grammar) | ? | – | – | dihapus | Kosakata/adverbia, bukan pola tata bahasa; tidak dideteksi. Disebut di SKILL.md sebagai kosakata. |
| させん | Slang N0 (ん) | ? | – | – | lisan/slang, di luar JLPT | ん-negation (mis. 逃がさん). |
| さねえ | Slang N0 (ん) | ? | – | – | lisan/slang, di luar JLPT | ねえ-contraction (mis. 逃がさねえ); hit kamishibai 2x. |
| させぬ | ? | ? | – | – | N2 | ぬ-klasik. Belum terverifikasi — tidak ada satu pun kolom sumber yang mendukung N2. |
| ものだ | N3 (#223) | N3 | N4 (lesson 26) + N3 (lesson 56) | N2 (#152; だものだ N3 #39) | N3 | Lesson 26 memuat ものだ sebagai pola mandiri (§3), bukan sekadar perbandingan わけだ. hanabira N2 berbeda. Detektor membedakan pola (ものだ/ものです/もんだ/たものだ) dari nomina biasa (食べるもの). |
| べきだ | N3 (terverifikasi) | N3 | N3 (lesson 56) | N3 (#95) | N3 | Bunpro N3 terverifikasi via pencarian web 28 Nov 2026 (judul halaman "べき (JLPT N3) \| Bunpro"); nomor grammar-point tidak tercantum di halaman. |
| べし | ? | ? | ? | ? | N1 | Dua sumber independen menaruhnya N1 (edewakaru: "〜べし｜JLPT N1"; elon.io: N1-level); Bunpro diduga N1 (belum terverifikasi langsung — Bunpro memblokir crawler). Putusan bundle N1; dihapus dari daftar kuno. |
| てしかたがない | ? | ? | N2 | ? | N3 | N3 menurut pengetahuan model, belum terverifikasi; jpnotes N2; Bunpro belum dicek langsung. Putusan bundle N3 (konservatif). Bentuk てしょうがない sama-sama N3. |
| てしょうがない | ? | ? | N2 | ? | N3 | jpnotes N2 (indeks gabungan); putusan bundle N3. Bentuk てしかたがない sama-sama N3. |

| てみる | ? | ? | N4 | N3/N4 | N4 | Minna bab 40 (kaiwa-live: 第40課 〜か・〜かどうか・〜てみる). hanabira N3/N4; jpnotes N4 (indeks baris 322). Putusan bundle N4 — pola dasar Minna Shokyū II. |
| てほしい | ? | ? | ? | N4 | N4 | hanabira N4 (daftar N4, 124 pola); kata ほしい di Minna bab 13 (MinnaNoDS). Tidak ada baris di indeks gabungan. Putusan bundle N4. |
| らしい | ? | ? | N5 | N3 | N4 | hanabira N3; jpnotes N5 (indeks baris 821). Daftar N4 menaruhnya N4. Putusan bundle N4 — pola dasar Minna. |
| おかげで | ? | ? | N3 | N3 | N4 | hanabira N3; jpnotes N3 (indeks baris 30). Daftar N4 menaruhnya N4; frasa おかげさまで di Minna bab 19 (MinnaNoDS, set phrase). Putusan bundle N4. |
| ようと思う | ? | ? | ? | N3/N4 | N4 | Minna bab 31 (kaiwa-live: 第31課 意向形 / 〜と思っています). hanabira N3/N4. Putusan bundle N4 — pola dasar Minna Shokyū II. |
| ばよかった | ? | ? | N3 | N3 | N4 | Minna bab 35 (bentuk 〜ば, kaiwa-live: 第35課 条件形 〜ば / 〜なら). hanabira N3; jpnotes N3 (indeks baris 716). Putusan bundle N4. |
| ところだ | ? | ? | N4 | ? | N4 | jpnotes N4 (indeks baris 398). Detektor dipindah N3 → N4 (ronde 3, V2). Putusan bundle N4. |
| ずに | ? | ? | N3 | N3 | N3 | hanabira N3; jpnotes N3 (indeks baris 163). Detektor dipindah N4 → N3 (ronde 3, V6). Putusan bundle N3. |
| ても | ? | ? | N4 | N3/N4 | N4 | hanabira N3/N4; jpnotes N4 (indeks baris 324; pelajaran 30 — pelajaran N4 yang mengajarkan 〜ても). Detektor tetap N4 (ronde 3, V2). Putusan bundle N4 — dasar N4: jpnotes N4 + hanabira N4 (〜てもいい); hanabira N3 (〜ても polos) berbeda. |
| たら | N4 (terverifikasi) | ? | N5 | – | N4 | Bunpro N4 terverifikasi via pencarian web 29 Nov 2026 (judul halaman "たら (日本語能力試験 N4) | Bunpro"); jpnotes N5 (indeks baris 221; pelajaran 09–10 — level pelajaran, bukan per pola); hanabira tidak punya entri 〜たら polos, tapi tiga pola N4 dibangun di atasnya (〜たらいい, 〜たらどうですか, 〜たらいかがですか); Minna bab 25 (kaiwa-live: 第25課 条件表現 〜たら・〜ても). Putusan bundle N4. |
| たがる | ? | ? | N5 | ? | N4 | hanabira tidak punya entri 〜たがる; Minna 1–50 tidak mengajarkan 〜たがる; jpnotes N5 (indeks baris 200, digabung 〜たい / 〜たがる / 〜ほしい — dipecah ronde 3; level pelajaran). Putusan bundle N4 mengikuti detektor + daftar N4 — dasar terlemah di antara 10 baris ini. |
| たり | ? | ? | N5 | N4/N5 | N4 | hanabira N4 (〜たり〜たり) DAN N5 (〜たり、〜たりします) — dua baris; jpnotes N5 (indeks baris 231; pelajaran 07 — level pelajaran); Minna bab 19 (Shokyū I). Putusan bundle N4 mengikuti hanabira N4 + detektor + daftar N4. |
| なら | ? | ? | N5 | ? | N4 | jpnotes N5 (indeks baris 522). Minna bab 35 (kaiwa-live: 第35課 条件形 〜ば / 〜なら) — bab 35 masuk Shokyū II (≈ N4). Detektor tetap N4 (ronde 3, V2). Putusan bundle N4. |
| んだ | ? | ? | N5 | ? | N4 | jpnotes N5 (indeks baris 656, 〜のだ / 〜んだ). Minna bab 26 (〜んです) — bab 26 masuk Shokyū II (≈ N4). Detektor tetap N4 (ronde 3, V2). Putusan bundle N4. Guard ronde 4 (U1): bentuk lampau む/ぶ/ぬ (読んだ) tidak ditandai. Batasan: batang hiragana berakhiran す/つ/う (すんだ, すすんだ, つつんだ, うんだ) masih ditandai palsu; bentuk berkanji (住んだ, 済んだ, 産んだ) tidak ditandai. "なんだ" ambigu antara 何だ (seruan) dan な-adj + んだ penjelas. |
| ばかりだ | N3 (terverifikasi) | ? | – | N2 | N3 | Bunpro N3 terverifikasi via pencarian web 29 Nov 2026 (judul halaman "ばかりだ (日本語能力試験 N3) | Bunpro"); nomor grammar-point tidak tercantum di halaman. hanabira N2 berbeda. Putusan bundle N3. Detektor hanya menandai Verb-て + ばかりだ (言ってばかりだ, "keadaan berlanjut"); 〜たばかり dan Nばかり (雨ばかりだ) TIDAK ditandai — makna N4 yang tidak bisa dibedakan dari kata benda + ばかりだ (hanabira N2 "仕事の失敗ばかりだ" vs N4 "Noun ばかり"). Guard ditambahkan ronde 4 (U2). |
| ないで | ? | ? | – | N3 | N4 | Minna bab 34 (kaiwa-live: 第34課 〜とおりに・〜あとで・〜ないで) — bab 34 masuk Shokyū II (≈ N4). hanabira N3. Daftar N4 menaruhnya N4. Putusan bundle N4. Guard ronde 4 (U1): ないでください (Minna bab 17, N5) tidak ditandai. |
Versi CSV yang sama (untuk mesin): `../data/level-per-source.csv`.
