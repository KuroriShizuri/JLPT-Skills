# Putusan bundle yang berbeda dari level tersulit

Aturan default indeks gabungan (`jlpt/data/grammar/grammar-index-combined.csv`):
kalau sumber berbeda dan belum ada putusan, pakai level **tersulit**
(angka N terkecil) dan tulis konfliknya di `catatan`. Ada **121 baris**
dengan ≥2 level berbeda di `level_sumber`.

Dua puluh tiga baris di bawah ini adalah **pengecualian** dari aturan itu:
`level_bundle` berbeda dari level tersulit di `level_sumber`. Setiap
baris punya dasar yang tertulis — tidak ada yang diputuskan diam-diam.
Definisi "tersulit" di sini memakai kolom `level_sumber` pada baris
indeks itu sendiri (bukan gabungan semua sumber di tempat lain).

| # | Pola | level_bundle | Level tersulit (`level_sumber`) | Dasar putusan |
|---|---|---|---|---|
| 1 | さえ〜ば | N3 | N2 (hanabira N2; jpnotes N3) | Baris tabel per-sumber: jpnotes N3 (lesson 40); Bunpro ?; hanabira N2 berbeda. |
| 2 | ざるを得ない | N2 | N1 (hanabira N1/N2; jpnotes N3) | Bunpro N2 (#397); lesson 44 jpnotes sendiri mengakui N2 di mayoritas referensi. |
| 3 | ずにはいられない | N3 | N2 (hanabira N2; jpnotes N3) | Bunpro N3 (#315); jpnotes N3 (lesson 53) sepakat. |
| 4 | てこそ | N2 | N1 (hanabira N1/N2; jpnotes N1) | Baris tabel per-sumber: hanabira N2 (#82; ada duplikat N1 #132). |
| 5 | てしょうがない / てしかたがない | N3 | N2 (jpnotes N2) | **Dasar terlemah — jujur dicatat:** N3 menurut pengetahuan model, belum terverifikasi; jpnotes N2 berbeda. Putusan konservatif (N3, bukan N2) supaya pola ini tetap ditandai di level N4. Kalau ada sumber terverifikasi yang menaruhnya N2, putusan ini harus ditinjau ulang. |
| 6 | てたまらない | N2 | N3 (jpnotes N3 — hanya itu yang tercatat di `level_sumber` baris ini) | Bunpro N2 + JLPTsensei N2 sepakat; jpnotes N3 (lesson 57) satu-satunya yang berbeda. (hanabira "でたまらない" N2 tercatat di baris terpisah.) |
| 7 | てはいけない | N5 | N4 (hanabira N4; jpnotes N5) | Bunpro N5 (#67); jpnotes N5 (lesson 05) sepakat. |
| 8 | なければならない | N5 | N4 (hanabira N4; jpnotes N5) | Baris tabel per-sumber: jpnotes N5, Minna bab 17 (Shokyū I), JLPTsensei N5; hanabira N4 berbeda. |
| 9 | ものだ | N3 | N2 (hanabira N2; jpnotes N3/N4) | Bunpro N3 (#223); JLPTsensei N3 sepakat. |
| 10 | おかげで | N4 | N3 (hanabira N3; jpnotes N3) | Baris tabel per-sumber: daftar N4; おかげさまで Minna bab 19 (set phrase); hanabira N3 + jpnotes N3 berbeda. |
| 11 | たがる | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 200 — baris gabungan 〜たい/〜たがる/〜ほしい, dipecah ronde 3); putusan N4 mengikuti detektor dan daftar N4. |
| 12 | たら | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 221); Minna bab 25 (条件表現 〜たら・〜ても). |
| 13 | たり | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 231, 〜たり〜たりする); putusan N4 mengikuti detektor dan daftar N4. |
| 14 | てほしい | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: hanabira N4 (daftar N4, 124 pola); kata ほしい Minna bab 13; tidak ada baris di indeks gabungan. |
| 15 | てみる | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: Minna bab 40; hanabira N3/N4; jpnotes N4 (indeks baris 322). |
| 16 | ても/でも | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: hanabira N3/N4; jpnotes N4 (indeks baris 324). |
| 17 | ないで | N4 | N3 (hanabira N3) | Baris tabel per-sumber: Minna bab 34; hanabira N3; daftar N4. |
| 18 | なら | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 522); Minna bab 35 (条件形 〜ば/〜なら). |
| 19 | のだ/んだ | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 656, 〜のだ/〜んだ); Minna bab 26 (〜んです). |
| 20 | ばかりだ | N3 | N2 (hanabira N2) | Bunpro N3 terverifikasi via pencarian web 29 Nov 2026 (judul halaman "ばかりだ (日本語能力試験 N3) | Bunpro"; nomor grammar-point tidak tercantum di halaman); hanabira N2 berbeda. |
| 21 | ばよかった | N4 | N3 (hanabira N3; jpnotes N3) | Baris tabel per-sumber: Minna bab 35 (bentuk 〜ば); hanabira N3; jpnotes N3 (indeks baris 716). |
| 22 | ようと思う | N4 | N3 (hanabira N3/N4) | Baris tabel per-sumber: Minna bab 31 (意向形/〜と思っています); hanabira N3/N4. |
| 23 | らしい | N4 | N3 (hanabira N3; jpnotes N5) | Baris tabel per-sumber: hanabira N3; jpnotes N5 (indeks baris 821); daftar N4; pola dasar Minna. |

## Cara memeriksa ulang

```bash
python3 -c "
import csv, re
rows = list(csv.DictReader(open('jlpt/data/grammar/grammar-index-combined.csv', encoding='utf-8')))
def levels(s):
    return set(re.findall(r'\b(N5|N4|N3|N2|N1)\b', s or ''))
diff = [r for r in rows
        if (lambda h, b: h and b.startswith('N') and b != h)(
            min(levels(r.get('level_sumber','')), key=lambda x: int(x[1:]), default=None),
            (r.get('level_bundle') or '').strip())]
print('bundle != hardest:', len(diff))
"
```

Harus mencetak `bundle != hardest: 23`. Kalau angkanya berubah, daftar
di atas harus diperbarui (tambah baris baru dengan dasarnya, atau
kembalikan baris itu ke level tersulit).

## Catatan

- Ke-23 baris ini semuanya tercakup oleh `tools/check_consistency.py`
  (yang membaca `jlpt/data/level-per-source.csv`): checker memastikan
  `level_bundle` di indeks sama dengan putusan bundle di tabel
  per-sumber untuk tiap pola.
- 98 baris konflik lainnya (121 − 23) mengikuti aturan default:
  `level_bundle` = level tersulit, konflik dicatat di `catatan`.
