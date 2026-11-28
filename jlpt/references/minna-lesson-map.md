# Peta Pelajaran Minna — Kata → Bab → Level JLPT

Minna no Nihongo adalah buku yang dipakai di kelas (kamishibainya
saja Bab 1–38). Peta ini menjawab pertanyaan yang tidak bisa dijawab
daftar JLPT sendirian: **"kata ini sudah dipelajari atau belum?"**

## Pemetaan bab → level

| Buku | Bab | Perkiraan level JLPT |
|---|---|---|
| Shokyū I | 1–25 | N5 |
| Shokyū II | 26–50 | N4 |

Kamishibai (Bab 1–38) = Shokyū I bab 1–25 + Shokyū II bab
26–38. Jadi untuk naskah itu, kata yang ada di bab 1–38 adalah kata
yang "sudah dipelajari" — walaupun kata itu tidak ada di daftar JLPT.

## Pola pencarian kata → bab (dari MinnaNoDS)

Dataset MinnaNoDS menyusun semua kosakata Shokyū I & II dalam satu
file YAML. Tiap kata punya:

```
- id: [2, 10]        # [nomor bab, nomor kata di bab itu]
  edition: [1, 2]    # edisi buku ke-1 / ke-2
  kanji: "新聞"
  kana: "しんぶん"
  romaji: "shinbun"
  meaning: {en: "newspaper", fr: "journal"}
```

**Cara memeriksa sebuah kata (dengan data yang dibundel):**

1. Cari kata di `jlpt/data/minna/minna-no-ds.yaml` (2.692 entri, bab
   1–50; tiap kata punya `id: [bab, nomor]`) atau di
   `jlpt/data/vocab-combined-index.csv` (kolom `minna_lesson`).
2. Kalau ketemu di bab N, kata itu selevel dengan bab N (bab 1–25 ≈
   N5, bab 26–50 ≈ N4).
3. Kalau tidak ketemu di bab mana pun sampai bab 38, kata itu belum
   dipelajari — perlakukan sebagai kata di atas level, kecuali
   itu kosakata topik/cerita (aturan 4 di `SKILL.md`).

Cara lama (dengan bukunya sendiri) tetap berlaku: cari kata di daftar
kosakata bab demi bab di buku Minna (daftar kata ada di awal tiap bab).

**Catatan lisensi (penting):** file YAML MinnaNoDS **kini dibundel** di
`jlpt/data/minna/minna-no-ds.yaml` (v2.0.0). Isi kosakatanya milik
3A Corporation; dataset hanya boleh dipakai bersamaan dengan bukunya,
bukan sebagai pengganti buku, dan tidak untuk penggunaan komersial.
Detail lisensi: `LICENSE-NOTES.md` di akar bundle. Data Minna lain di
paket ini: `jlpt/data/minna/k1ng440-vocab.json` (2.156 kartu, bab 1–50,
deck CC BY-SA 4.0) dan `jlpt/data/minna/minna-lesson-counts.csv`
(hitungan kata per bab). Perbandingan jumlah: MinnaNoDS 2.692 kata vs
k1ng440 2.156 kata untuk bab 1–50 — selisih ~536 kata dijelaskan oleh
perbedaan sumber (MinnaNoDS langsung dari buku; k1ng440 dari scrape
web) dan varian edisi; keduanya dipertahankan apa adanya, tidak ada
yang dipilih sebagai "yang benar".

## Contoh kalibrasi (naskah kamishibai, target N4)

Hasil cek terhadap daftar JLPT (elzup, yang dibundel di `data/`):

| Kata | Daftar JLPT | Artinya untuk skill |
|---|---|---|
| 尊敬 | N3 | Di atas N4 — ganti atau jelaskan dengan N4 |
| 期待 | N3 | Di atas N4 — ganti atau jelaskan dengan N4 |
| 王 | N3 | Kata cerita (raja) — boleh dipertahankan (aturan 4) |
| 任務 | N1 | Kata cerita (misi) — boleh dipertahankan (aturan 4) |
| 兵士 | N1 | Kata cerita (prajurit) — boleh dipertahankan (aturan 4) |
| 剣 | tidak ada di N5–N1 | Kata umum yang tidak masuk daftar JLPT — periksa bab Minna, jangan langsung menghakimi |

## Pola pipeline deck (dari k1ng440/minna-no-nihongo-anki)

Deck Anki Minna yang diperkaya dibangun dengan pipeline berikut
(didokumentasikan sebagai pola alat — **tidak dibangun ulang** di paket
ini, karena butuh Ollama/edge-tts/jaringan):

```
scrape (daftar kata Minna) → fetch (arti, bacaan, kalimat contoh)
  → clean (rapikan, hapus duplikat)
  → enrich (aksen nada kanjium, SVG urutan goresan KanjiVG,
            kalimat contoh Tatoeba)
  → audio (edge-tts, suara asli per kata)
  → build (deck .apkg, kartu kuis 4 opsi per bab)
```

Hasilnya: 2.156 kata Minna bab 1–50, deck ~55 MB. Kode MIT; deck
CC BY-SA 4.0. Pola ini dipakai sebagai acuan kalau suatu hari paket
ini perlu membangun data latihannya sendiri — dengan catatan lisensi
di atas tetap berlaku.
