README UNTUK AGENT — Skill humanizer-jepang v2.0.1
=================================================

Skill ini dibuat untuk pembelajar bahasa Jepang level N4.
Fungsinya: menyunting teks bahasa Jepang supaya terbaca seperti tulisan
pembelajar N4, bukan keluaran AI. Caranya bukan mengacak teks, melainkan
KALIBRASI LEVEL: hanya tata bahasa dan kosakata N5+N4, hanya kanji N5+N4,
ritme kalimat yang tidak seragam.

ATURAN NOL REDIRECT: tidak ada satu pun langkah skill ini yang membuka situs
web siapa pun. Semua pengecekan memakai alat dan data yang dibundel di paket
ini (metrik.py dan data CSV di skill jlpt). URL hanya ada di
references/sources.md sebagai sitasi asal-usul data — bukan langkah kerja.

CARA PASANG
-----------
1. Ekstrak zip ini ke ~/workspace/custom-skills/ sehingga menjadi:
   ~/workspace/custom-skills/humanizer-jepang/SKILL.md
   ~/workspace/custom-skills/humanizer-jepang/references/jlpt-n4-grammar.md
   ~/workspace/custom-skills/humanizer-jepang/references/jlpt-n3plus-flags.md
   ~/workspace/custom-skills/humanizer-jepang/references/ai-tells-jepang.md
   ~/workspace/custom-skills/humanizer-jepang/references/sources.md
   ~/workspace/custom-skills/humanizer-jepang/scripts/metrik.py
   (dan data kosakata di skill jlpt: data/vocab-n5-min.csv dan
   data/vocab-n4-min.csv, di folder sebelahnya)
2. Baca SKILL.md sampai habis.
3. Uji metriknya:
   python3 ~/workspace/custom-skills/humanizer-jepang/scripts/metrik.py <berkas-teks-jepang>
   (atau: cat teks.txt | python3 scripts/metrik.py -)
4. Laporkan hasilnya ke user: versi skill, hasil uji metrik pada contoh
   di SKILL.md (teks AI harus ketemu 3+ temuan N3+, teks N4 harus 0),
   dan skill sudah siap dipakai atau belum.

ATURAN PAKAI
------------
- Trigger: /humanizer-jp — dipakai setiap kali user minta rapikan teks
  Jepang, terjemahan, atau cek gaya Jepang.
- Level DIKUNCI di N4. Jangan pernah memakai pola N3 ke atas (daftarnya di
  references/jlpt-n3plus-flags.md). Kalau makna hanya bisa disampaikan
  dengan pola N3, pecah jadi dua kalimat N4.
- Makna, angka, nama, dan tanggal TIDAK BOLEH berubah. Kalau terjemahan
  sumber salah secara faktual, laporkan sebagai poin konfirmasi, jangan
  diam-diam dibetulkan.
- Metrik di scripts/metrik.py adalah DIAGNOSTIK tanpa ambang lolos/gagal.
  Jangan jadikan angkanya vonis. Suara penulis menang atas skor.

SUMBER DATA (dibundel di paket — tidak perlu unduh apa pun)
----------------------------------------------------------
- Kosakata N5 (718 kata) dan N4 (668 kata): data/vocab-n5-min.csv dan
  data/vocab-n4-min.csv di skill jlpt (data dari elzup/jlpt-word-list,
  berbasis tanos, lisensi MIT).
- Daftar tata bahasa JLPT N5–N1, 828 pola: disalin ke
  references/jlpt-n4-grammar.md dan references/jlpt-n3plus-flags.md
  (asal: hanabira; lihat references/sources.md).
- Referensi tata bahasa tambahan: jpnotes (93 pelajaran, 553 poin) —
  sumber pendukung (level pelajaran, bukan per pola); penentu kalau
  sumber berbeda: Bunpro, lihat ../jlpt/references/level-per-source.md.

YANG TIDAK DIPAKAI (sengaja)
----------------------------
Alat humanizer GitHub (fromleda/text-humanizer, anasu1/text-humanizer,
lynote-ai/humanize-text) TIDAK dipakai: mereka butuh API key DeepSeek
(berbayar), tidak mengkalibrasi level JLPT, dan hasilnya tidak bisa
dipertanggungjawabkan sebagai tulisan pembelajar. Jangan pasang mereka.
TIDAK ADA situs web yang dibuka dan TIDAK ADA aplikasi yang direkomendasikan.
