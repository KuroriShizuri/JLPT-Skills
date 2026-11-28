# Pola & Metode — JLPT-Skills v2.0.1

Pola kerja yang diadopsi dari proyek lain (hanya polanya — tidak ada kode
aplikasi yang disalin, tidak ada langkah yang membuka situs). Semua sumber
dikutip dengan nama saja; asal-usul lengkap ada di
`jlpt/references/sources.md`.

## 1. Review gate untuk port Rust — checklist 10 poin (rust-anything)

Dipakai sebagai gerbang review setiap kali `tools/jlpt-check-rs/` diubah.
Port dinyatakan selesai hanya kalau **perilaku sama, bukan hanya tes lolos**.

1. Setiap kasus yang direkam cocok (output Rust = output Python yang direkam).
2. `fmt`, `clippy` dengan warning sebagai error, `cargo test`.
3. `unsafe` hanya dengan komentar `// SAFETY:` (minimal, terisolasi).
4. Tanpa `unimplemented!` / stub; tidak ada yang tertinggal.
5. Setiap tempat kode asli sengaja gagal (throw / raise / error) tercakup
   oleh satu kasus gagal yang direkam.
6. Tanpa `unwrap` / `expect` / `panic!` di fungsi yang kode aslinya
   mengembalikan error — kembalikan `Err`. Panic Rust tidak pernah sama
   dengan error yang direkam.
7. Port ≤ 3× baris kode asli + 50 (impor + signature); kalau lebih, pakai
   crate yang terdaftar dan lipat kode berulang.
8. Modul bisa dibangun; semua ekspor ada.
9. **Anti-curang:** gate gagal kalau port menulis jawaban rekaman ke dalam
   kodenya, tes/assertion-nya lebih sedikit daripada gate lolos terakhir,
   atau berjalan di atas `cases.jsonl` yang sudah diedit. Hitung setiap
   hasil; jangan pernah melemahkan tes atau rekaman.
10. Tes sendiri juga jalan (unit test Rust di `port.rs` untuk kasus yang
    dipikirkan sendiri — `cargo test` lolos tanpa tes membuktikan apa-apa;
    kasus rekamanlah buktinya).

Aturan pendukung yang ikut dipakai:

- **Satu unit per putaran, maksimal 3 putaran.** Satu untuk port, lalu satu
  per diff/gate yang gagal. Lebih dari itu: berhenti, laporkan sisa
  mismatch, tanya manusia.
- **Bug di-port apa adanya**, lalu diperbaiki di perubahan terpisah SETELAH
  gate lolos — tiap kasus yang berubah dicatat di `known-diffs.jsonl`
  beserta alasannya. Perubahan yang mem-port sekaligus memperbaiki tidak
  bisa dibedakan dari regresi.
- **Mismatch adalah perbedaan perilaku: perbaiki port, jangan rekaman.**
  Perbedaan yang disengaja butuh persetujuan user dulu, lalu satu baris per
  kasus di `known-diffs.jsonl`; kasus itu lolos hanya dengan hasil yang
  persis itu, dan gate gagal begitu kasus itu tidak lagi berbeda — hapus
  barisnya saat itu.
- **Aturan macet (stall rule):** kalau tiga perubahan beruntun pada
  `port.rs` tidak menambah satu pun kasus yang cocok, berhenti mengedit;
  tunjukkan sisa mismatch ke user — mungkin dia tahu aturan yang hilang,
  atau memutuskan fungsi itu tetap di bahasa aslinya.
- **Lapor-lalu-tunggu:** setelah gate lolos, laporkan apa yang berubah
  (berkas, fungsi, bench, risiko sisa) — dan **tunggu persetujuan user
  sebelum unit berikutnya**.
- **Float:** kode numerik jarang memberi float identik-bit; dengan
  persetujuan user, toleransi 1e-9 dari nilai yang lebih besar (absolut di
  bawah 1). Integer/string harus sama persis. Jangan pernah melebarkan
  toleransi supaya mismatch hilang.

## 2. Alur belajar empat fase (learnbot-mcp)

Dipakai sebagai kerangka kurikulum di `docs/flowchart.md` dan desain
latihan di `jlpt/data/practice/README.md`.

| Fase | Tujuan | Bentuk di paket ini |
|---|---|---|
| 1 — Fondasi | Kana + kosakata dasar | Daftar kata per level di `jlpt/data/vocab/`; kartu per bab Minna di `jlpt/data/minna/` |
| 2 — Pelajaran terstruktur | Tata bahasa + kosakata terpandu | Indeks pola gabungan `jlpt/data/grammar/grammar-index-combined.csv`; pelajaran jpnotes di `jlpt/references/jpnotes-lessons/` |
| 3 — Membaca + mendengarkan | Keterampilan reseptif selevel | Bank soal bacaan di `jlpt/data/practice/jpnotes-questions/` (dokkai); soal choukai dipakai tanpa audio — baca stem-nya sebagai latihan baca |
| 4 — Produksi aktif | Output + retensi | Tulis kalimat bebas pakai pola baru, lalu periksa ulang dengan metrik (loop di flowchart); `lesson_differentiate` sebagai operator naik level: ambil satu pelajaran, naikkan satu level, kerjakan lagi |

**Dua lapis alat (two-tier):** alat referensi offline (cek level kata,
cek bab Minna, cek pola — dari data yang dibundel) harus tetap jalan
tanpa apa pun; alat generatif (tulis ulang, buat soal) berdiri di atasnya.
Lapis offline adalah pola ketahanannya: kalau lapis atas tidak bisa jalan,
pemeriksaan level tetap bisa dilakukan.

**Pisah kuis dan penyerahan (SM-2 split):** ambil soal yang jatuh tempo
dan catat hasilnya adalah dua langkah terpisah — lihat desain latihan di
`jlpt/data/practice/README.md`.

**Produksi mengalahkan pengenalan:** lulus JLPT tidak butuh bicara atau
menulis, tapi skill ini menuntut produksi — pelajar harus menyusun kalimat
sendiri, bukan hanya memilih jawaban yang benar.

## 3. Struktur kurikulum 140 pelajaran (kaiwa.live)

Peta tiering yang dipakai untuk menyusun urutan belajar N5 → N1. Data
kurikulumnya dibundel di `jlpt/data/curriculum/kaiwa-live/`.

| Blok | Pelajaran | Isi |
|---|---|---|
| 0-level | — | Hiragana & Katakana |
| Minna no Nihongo Shokyū I & II (N5–N4) | 50 | 1.135+ kata inti, 144+ pola tata bahasa; tiap pelajaran: Belajar → Latih → Uji |
| N3 menengah | 30 | Kehidupan sosial sehari-hari, toko, perjalanan, komunikasi kantor |
| N2 menengah-atas | 30 | Email bisnis, pengumuman, artikel koran, matriks keigo (sonkeigo / kenjougo / teineigo), 6 jenis kolokasi inti |
| N1 mahir | 30 | Tajuk rencana, esai filosofis/ilmiah, analisis argumen abstrak, kesalahan keigo ganda (二重敬語), perbedaan sinonim yang halus |
| **Total** | **140** | |

Per-bentuk pelajaran (blok Minna): tahap Belajar → Latih → Uji, dengan
furigana di seluruh teks.

Pola yang dicuri dari desain ini:

- **Pelapor Cakupan Kurikulum (Coverage Reporter):** audit otomatis setiap
  pelajaran × 5 keterampilan (Kosakata, Tata Bahasa, Kanji, Membaca,
  Mendengarkan) — matriks kelengkapan, bukan checklist manual. Untuk paket
  ini: sebelum menyebut satu level "siap", periksa kelima sumbu itu
  terhadap data yang dibundel.
- **Trio tata kelola ujian (exam governance):** (1) rollback transaksional
  — satu soal rusak dalam impor massal membatalkan seluruh impor;
  (2) gerbang snapshot publikasi — publikasi pertama-tama memotret konten,
  dan publikasi diblokir kalau snapshot gagal; (3) jaminan log audit —
  kalau penulisan audit gagal, perubahan state langsung dibatalkan.
  Dipakai sebagai pola untuk setiap alur publikasi konten (termasuk rilis
  bundle ini: snapshot dulu, baru rilis).
- **Next Best Action:** dari analisis area lemah, rekomendasikan SATU tugas
  terpenting hari itu — bukan dashboard berisi segalanya. Latihan sesudah
  perbaikan teks mengikuti aturan ini: satu pola yang salah → satu set
  latihan untuk pola itu dulu.
- **SM-2 + idempotensi:** jadwal pengulangan mengikuti kurva lupa
  Ebbinghaus; satu tugas review per pelajaran per hari tidak boleh ganda
  (batasan di lapisan data, bukan hanya di tampilan).
- **Loop pelatih bicara:** giliran bicara hands-free → transkripsi +
  koreksi langsung → panel penampung kosakata baru (furigana + arti) →
  laporan akhir sesi (pelafalan, kelancaran, kesalahan tata bahasa).
  Persona adalah pemilih kesulitan/register, bukan hiasan.

## 4. Yang TIDAK diadopsi (dan alasannya)

- **Reikun** (pencarian semantik RRF + BM25, Qdrant, LLM): butuh Docker +
  Qdrant + API key; pola pencariannya dicatat, aplikasinya tidak dipakai.
- **Hifumi** (aplikasi flashcard): aplikasi — dikeluarkan (aturan: tanpa
  aplikasi). Pola kartu per bab Minna-nya dipakai lewat data
  `jlpt/data/minna/`.
- **K1ng440 deck builder**: pipeline-nya butuh Ollama/edge-tts/jaringan —
  didokumentasikan sebagai pola di `jlpt/references/minna-lesson-map.md`,
  tidak dibangun ulang. Datanya (`k1ng440-vocab.json`) dibundel.
- Angka-angka klaim penulis (mis. hit-rate pencarian, jumlah soal di satu
  proyek) diperlakukan sebagai **klaim penulis, bukan fakta terverifikasi**
  — jangan dikutip sebagai angka resmi paket ini.
