# Agent Self-Test — JLPT-Skills v2.0.1 (putaran pertama)

Tanggal: 28 November 2026. Dilakukan oleh subagent penulis skill ini
dengan simulasi **fresh-eyes**: hanya mengikuti instruksi `SKILL.md`
(+ file yang dirujuknya), tanpa pengetahuan tambahan dari proses
penulisan. Teks uji (a) dan (b) adalah vektor yang sudah ada; teks uji
(c) dibuat baru untuk self-test ini.

Perintah yang dipakai (dari `~/workspace/jlpt-skills-v11/`):

```sh
python3 jlpt/scripts/metrik.py --level N4 /tmp/uji-ai.txt
python3 jlpt/scripts/metrik.py --level N4 /tmp/uji-n4.txt
python3 jlpt/scripts/metrik.py --level N4 /tmp/uji-campur.txt
python3 humanizer-jepang/scripts/metrik.py /tmp/uji-campur.txt
# ... lalu pada hasil tulis ulang:
python3 jlpt/scripts/metrik.py --level N4 /tmp/uji-campur-rewrite.txt
python3 humanizer-jepang/scripts/metrik.py /tmp/uji-campur-rewrite.txt
```

## (a) /tmp/uji-ai.txt — harus sama dengan angka baru

Hasil `jlpt/scripts/metrik.py`: N5=4, N4=4, N3=0, N2=0, N1=0.
Hasil `humanizer-jepang/scripts/metrik.py`: level N3+ = 4; naturalness
1x [P1 JA-TL-04] サ変名詞 + を行う/実施する/実行する; `rewrite_priority_score` 32
(`light_pass`). **LOLOS** — sama persis dengan angka yang dihitung
setelah putusan level.

## (b) /tmp/uji-n4.txt — harus 0

Hasil kedua skrip: level 0, naturalness 0, skor 0 (`none`).
**LOLOS.**

## (c) Teks uji campuran (baru) — routing + kualitas tulis ulang

Teks uji (`/tmp/uji-campur.txt`), target tidak disebut → default N4 +
naturalness (node A1–A2 flowchart):

> 私は2025年に東京で3人の友達と会いました。さらに、私たちはこの問題を解決することができると考えました。まず、田中さんは新しい計画を立てるべきだと言いました。さらに、田中さんは計画を実行しようとしました。しかし、雨が降ったので、行かざるを得ませんでした。このように、計画は大切だ。雨の日に出かけるのは大変だ。

### Klasifikasi input (node A1–A2)

- Jenis teks: narasi. Target: tidak disebut → default N4. Cabang:
  keduanya (level + naturalness) → LEVEL dulu, lalu naturalness.

### Klasifikasi temuan + ID (node E)

| Temuan | Kategori | Prioritas |
|---|---|---|
| ざるを得ませんでした | LEVEL-N2 | perbaiki (di atas target) |
| べきだ | LEVEL-N3 | perbaiki (di atas target) |
| ようとする (実行しようとしました) | LEVEL-N3 | perbaiki (di atas target) |
| 解決することができる | JA-TL-05 | P1 — perbaiki langsung |
| さらに 2x (+ まず, このように) | JA-AI-11 | P2 — perbaiki dengan konteks |
| 敬体 5x / 常体 2x (大切だ / 大変だ) | JA-WR-21 | P1 — perbaiki langsung |

Hasil skrip: `jlpt` N4 = 3; `humanizer` level = 3, naturalness = 3,
skor 88 (`full_pass`). **Routing LOLOS** — kedua cabang menyala
(level + naturalness) dan tiap temuan punya ID + prioritas.

### Routing + tulis ulang (node H–I)

LEVEL dulu: べきだ → 立てたほうがいい; ようとする →
実行してみました; ざるを得ませんでした → 行かなければなりませんでした.
Lalu naturalness P1 → P2: JA-TL-05 → 解決できる; JA-WR-21 → satukan
ke 敬体 (大切です / 大変です); JA-AI-11 → さらに kedua dan このように
dihapus, さらに pertama + まず dipertahankan.

Hasil tulis ulang (`/tmp/uji-campur-rewrite.txt`):

> 私は2025年に東京で3人の友達と会いました。さらに、私たちはこの問題を解決できると考えました。まず、田中さんは新しい計画を立てたほうがいいと言いました。田中さんは計画を実行してみました。しかし、雨が降ったので、行かなければなりませんでした。計画は大切です。雨の日に出かけるのは大変です。

### Verifikasi ulang (node J)

`jlpt` N4 = 0; `humanizer` level = 0, naturalness = 0, skor 0
(`none`). Satu putaran, tanpa loop tambahan.

### Pemeriksaan kualitas tulis ulang (wajib — bukan cuma angka)

- **(a) Makna sama dengan aslinya: LOLOS.** Semua proposisi
  dipertahankan: bertemu 3 teman di Tokyo 2025; berpikir bisa
  menyelesaikan masalah; Tanaka menyarankan rencana baru; Tanaka
  mencoba menjalankan rencana; hujan → harus pergi; rencana itu
  penting; keluar di hari hujan itu berat. Satu nuansa yang dicatat:
  ようとする → てみる — keduanya menyatakan "mencoba" (padanan yang
  ditulis skill ini sendiri di Langkah 2); bukan perubahan makna.
- **(b) Angka/nama tidak berubah: LOLOS.** 2025年, 東京, 3人,
  田中さん — keempatnya hadir utuh di hasil tulis ulang, tanpa
  perubahan ejaan maupun jumlah.
- **(c) Level sudah sesuai target (N4): LOLOS.** Kedua skrip: 0
  temuan di atas N4 pada hasil tulis ulang.
- **(d) Kedengaran natural: LOLOS.** Satu gaya 敬体 penuh (7/7
  kalimat berakhiran sopan); さらに tinggal 1x; tidak ada
  することができる; tidak ada penutup template. Dibaca sebagai
  narasi pembelajar N4 yang wajar.

## Temuan self-test (putaran 1) — diperbaiki, lalu diulang

Self-test putaran 1 menemukan DUA bug nyata (bukan ambiguitas wording)
dan keduanya diperbaiki sebelum putaran 2:

1. **Bentuk sopan pola N2/N3 tidak terdeteksi.** Teks uji memakai
   行かざるを得ませんでした — detektor hanya punya entri literal
   ざるを得ない (butuh ない), jadi tidak menyala. Celah yang sama
   untuk かねません dan ずにはいられません. Perbaikan: entri bentuk
   sopan ditambahkan di ketiga berkas kode (`jlpt/scripts/metrik.py`,
   `humanizer-jepang/scripts/metrik.py`,
   `tools/jlpt-check-rs/src/main.rs` — N3PLUS + N2_PATTERNS sesuai
   arsitektur list). Tidak ada vektor lama yang berubah angkanya
   (bentuk sopan ini 0x di semua vektor lama — dicek dengan grep).
   Catatan: かねません ambigu (bisa dari かねる N2 maupun かねない
   N2) — catatannya menyebut kedua bacaan dan meminta bedakan dari
   konteks.
2. **WR-21 salah hitung でした/ません sebagai 常体.** Regex akhiran
   plain `した` ikut cocok di dalam でした, dan regex 敬体 tidak
   mengenal でした/ません — sehingga "できませんでした" terhitung
   常体. Perbaikan di `humanizer-jepang/scripts/metrik.py`: regex
   敬体 ditambah `でした|ません`; regex 常体 memakai lookbehind
   `(?<![まで])`. Dampak angka: kamishibai WR-21 berubah 敬体 54x /
   常体 20x → 58x / 16x (temuan tetap 1x, skor tetap 100); uji-ai
   tetap 2x/2x; uji-campur putaran 1 yang sempat 4x/2x menjadi 5x/1x
   — karena itu teks uji direvisi (tambah satu kalimat plain asli)
   supaya WR-21 tetap teruji.
3. **Bukan bug (dicek, tidak diubah):** sempat diduga regex
   ようとする melewatkan しようと/こようと (する/くる tak beraturan).
   Verifikasi menunjukkan keduanya SUDAH tertangkap lewat substring
   ようと (よ ada di baris-o) — kamishibai 4x sudah termasuk
   仲直りしようと決心しました (baris 528). Tidak ada perubahan.

Putaran 2 (setelah perbaikan + revisi teks uji): semua pemeriksaan
(a), (b), (c) dan kualitas (a)–(d) di atas **LOLOS**.

## Verdict: LOLOS (putaran 2)

- (a) uji-ai = angka baru persis (N5=4, N4=4, humanizer 4 + 1
  naturalness, skor 32).
- (b) uji-n4 = 0 di semua metrik.
- (c) teks campuran: routing benar (LEVEL dulu → naturalness
  P1→P2→P3), hasil tulis ulang lolos keempat pemeriksaan kualitas
  (a) makna sama, (b) angka/nama utuh, (c) level N4 (0 temuan),
  (d) natural.
