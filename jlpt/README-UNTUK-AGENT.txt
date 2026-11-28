README UNTUK AGENT — Skill jlpt v2.0.1 (N5–N1)
=================================================

Skill ini dibuat untuk pembelajar bahasa Jepang level N4. Fungsinya: memeriksa dan menyesuaikan teks bahasa Jepang
ke level JLPT target — N5, N4, N3, N2, atau N1. Caranya KALIBRASI LEVEL:
hanya tata bahasa dan kosakata pada atau di bawah level target, hanya kanji
selevel, ritme kalimat yang tidak seragam. Level default adalah N4. Skill pendampingnya adalah humanizer-jepang (versi N4 yang mendalam).

ATURAN NOL REDIRECT: tidak ada satu pun langkah skill ini yang membuka situs
web siapa pun. Semua pengecekan memakai alat dan data yang dibundel di paket
ini (metrik.py, jlpt-check, server MCP, CSV kosakata). URL hanya ada di
references/sources.md sebagai sitasi asal-usul data — bukan langkah kerja.

CARA PASANG
-----------
1. Ekstrak zip ini ke ~/workspace/custom-skills/ sehingga menjadi:
   ~/workspace/custom-skills/jlpt/SKILL.md
   ~/workspace/custom-skills/jlpt/references/level-n5.md
   ~/workspace/custom-skills/jlpt/references/level-n3.md
   ~/workspace/custom-skills/jlpt/references/level-n2-n1.md
   ~/workspace/custom-skills/jlpt/references/sources.md
   ~/workspace/custom-skills/jlpt/references/minna-lesson-map.md
   ~/workspace/custom-skills/jlpt/scripts/metrik.py
   ~/workspace/custom-skills/jlpt/data/vocab-n5-min.csv
   ~/workspace/custom-skills/jlpt/data/vocab-n4-min.csv
   (dan skill humanizer-jepang di folder sebelahnya, kalau belum terpasang)
2. Baca SKILL.md sampai habis, lalu references/sources.md.
3. Uji metriknya:
   python3 ~/workspace/custom-skills/jlpt/scripts/metrik.py --level N4 <berkas-teks-jepang>
   python3 ~/workspace/custom-skills/jlpt/scripts/metrik.py --level N5 <berkas-teks-jepang>
   (atau: cat teks.txt | python3 scripts/metrik.py --level N3 -)
   (atau jalankan server MCP di mcp/server.py dan panggil check_text)
4. Laporkan hasilnya ke user: versi skill, hasil uji metrik pada contoh
   di SKILL.md, dan skill sudah siap dipakai atau belum.

ATURAN PAKAI
------------
- Trigger: /jlpt — dipakai setiap kali user minta cek level, sesuaikan
  level (N5/N4/N3/N2/N1), tulis ulang teks Jepang, atau latihan JLPT.
- Level DIKUNCI di level target yang diminta (default N4). Jangan pernah
  memakai pola di atas level target. Kalau makna hanya bisa disampaikan
  dengan pola di atas level, pecah jadi dua kalimat selevel.
- Makna, angka, nama, dan tanggal TIDAK BOLEH berubah. Kalau terjemahan
  sumber salah secara faktual, laporkan sebagai poin konfirmasi, jangan
  diam-diam dibetulkan.
- Kosakata topik/cerita (nama tokoh, tempat, istilah cerita) BOLEH di atas
  level — yang wajib selevel adalah TATA BAHASA dan kata umum.
- Metrik di scripts/metrik.py adalah DIAGNOSTIK tanpa ambang lolos/gagal.
  Jangan jadikan angkanya vonis. Suara penulis menang atas skor.
- Kalau dua sumber berbeda pendapat soal level sebuah pola, penentunya
  Bunpro (lihat jlpt/data/level-per-source.csv); nomor pelajaran jpnotes
  hanya sumber pendukung (level pelajaran, bukan per pola; N5: 0–17,
  N4: 18–34, N3: 35–58, N2: 59–75, N1: 76–92). Ini fakta pemetaan,
  bukan langkah membuka situs.
- Verifikasi ulang WAJIB setelah setiap penulisan ulang; maksimal 3 putaran
  tanpa bertanya ke user (lihat flowchart di docs/flowchart.md).

CEK LEVEL KATA DAN TATA BAHASA (OFFLINE, DATA DIBUNDEL)
------------------------------------------------------
- Kata: cari di data/vocab-combined-index.csv (14.995 kata unik)
  atau data/vocab-n5-min.csv dan data/vocab-n4-min.csv
  (atau panggil alat MCP vocab_level). Format tiap baris di indeks
  gabungan: expression,reading,meaning_en,level_bluskyo,level_elzup,
  level_kaiwa,minna_lesson,noken_lesson,k1ng440_lesson,sources.
- Kata Minna: lihat references/minna-lesson-map.md (bab 1–25 ≈ N5,
  bab 26–50 ≈ N4).
- Tata bahasa: daftar pola di references/ (level-n5.md, level-n3.md,
  level-n2-n1.md) dan humanizer-jepang/references/jlpt-n4-grammar.md.
- Diagnostik lengkap: scripts/metrik.py --level <TARGET> (atau
  jlpt-check --level <TARGET>, atau alat MCP check_text).

ALUR BELAJAR (CEK -> TULIS ULANG -> LATIH -> PRODUKSI)
------------------------------------------------------
1. Cek teks dengan metrik.py --level (atau jlpt-check / MCP check_text).
2. Tulis ulang ke level target (Langkah 2–4 di SKILL.md).
3. Latih: buat 5 soal per pola yang tadi salah dari data yang dibundel
   (soal kosakata dari data/vocab-*.csv, soal tata bahasa dari daftar
   pola di references/). Ulang dengan jeda (hari ini, besok,
   3 hari lagi, seminggu lagi).
4. Produksi: tulis 5–10 kalimat bebas memakai pola yang baru dipelajari,
   lalu periksa lagi dengan Langkah 1.

YANG TIDAK DIPAKAI (SENGAJA)
----------------------------
- TIDAK ADA situs web yang dibuka dan TIDAK ADA aplikasi yang
  direkomendasikan. Reikun, learnbot-mcp, hifumi, kaiwa.live,
  dlut-nihongo-quiz, dan noken TIDAK DIINSTAL dan TIDAK DIPAKAI sebagai
  langkah kerja — yang ada di paket ini hanyalah skill, alat (skrip +
  CLI Rust + server MCP), data, dan dokumen.
- Alat humanizer GitHub (fromleda/text-humanizer, anasu1/text-humanizer,
  lynote-ai/humanize-text) TIDAK dipakai: butuh API key DeepSeek (berbayar),
  tidak mengkalibrasi level JLPT. Jangan pasang mereka.
