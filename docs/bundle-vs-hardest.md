# Putusan bundle yang berbeda dari level tersulit

Aturan default indeks gabungan (`jlpt/data/grammar/grammar-index-combined.csv`):
kalau sumber berbeda dan belum ada putusan, pakai level **tersulit**
(angka N terkecil) dan tulis konfliknya di `catatan`. Ada **121 baris**
dengan ≥2 level berbeda di `level_sumber`.

Dua puluh sembilan baris di bawah ini adalah **pengecualian** dari aturan itu:
`level_bundle` berbeda dari level tersulit di `level_sumber`. Setiap
baris punya dasar yang tertulis — tidak ada yang diputuskan diam-diam.
Definisi "tersulit" di sini memakai kolom `level_sumber` pada baris
indeks itu sendiri (bukan gabungan semua sumber di tempat lain).

| # | Pola | level_bundle | Level tersulit (`level_sumber`) | Dasar putusan |
|---|---|---|---|---|
| 1 | さえ〜ば | N3 | N2 (hanabira N2; jpnotes N3) | Baris tabel per-sumber: jpnotes N3 (lesson 40); Bunpro N3 (terverifikasi 29 Nov 2026); hanabira N2 berbeda. |
| 2 | ざるを得ない | N2 | N1 (hanabira N1/N2; jpnotes N3) | Bunpro N2 (#397); lesson 44 jpnotes sendiri mengakui N2 di mayoritas referensi. |
| 3 | ずにはいられない | N3 | N2 (hanabira N2; jpnotes N3) | Bunpro N3 (#315); jpnotes N3 (lesson 53) sepakat. |
| 4 | てこそ | N2 | N1 (hanabira N1/N2; jpnotes N1) | Baris tabel per-sumber: hanabira N2 (#82; ada duplikat N1 #132). |
| 5 | てたまらない | N2 | N3 (jpnotes N3 — hanya itu yang tercatat di `level_sumber` baris ini) | Bunpro N2 + JLPTsensei N2 sepakat; jpnotes N3 (lesson 57) satu-satunya yang berbeda. (hanabira "でたまらない" N2 tercatat di baris terpisah.) |
| 6 | てはいけない | N5 | N4 (hanabira N4; jpnotes N5) | Bunpro N5 (#67); jpnotes N5 (lesson 05) sepakat. |
| 7 | ものだ | N3 | N2 (hanabira N2; jpnotes N3/N4) | Bunpro N3 (#223); JLPTsensei N3 sepakat. |
| 8 | たがる | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 200 — baris gabungan 〜たい/〜たがる/〜ほしい, dipecah ronde 3); putusan N4 mengikuti detektor dan daftar N4. Bunpro N4 terverifikasi (29 Nov 2026). |
| 9 | たら | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 221); Minna bab 25 (条件表現 〜たら・〜ても). |
| 10 | てほしい | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: hanabira N4 (daftar N4, 124 pola); kata ほしい Minna bab 13; tidak ada baris di indeks gabungan. Bunpro N4 terverifikasi (29 Nov 2026). |
| 11 | てみる | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: Minna bab 40; hanabira N3/N4; jpnotes N4 (indeks baris 322). Bunpro N4 terverifikasi (29 Nov 2026). |
| 12 | ても/でも | N4 | N3 (hanabira N3/N4; jpnotes N4) | Baris tabel per-sumber: hanabira N3/N4; jpnotes N4 (indeks baris 324). Bunpro: halaman grammar-point tidak ditemukan setelah 3 percobaan (29 Nov 2026). |
| 13 | ないで | N4 | N3 (hanabira N3) | Baris tabel per-sumber: Minna bab 34; hanabira N3; daftar N4. Bunpro N4 terverifikasi via pengumuman resmi (29 Nov 2026). |
| 14 | なら | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 522); Minna bab 35 (条件形 〜ば/〜なら). Bunpro N4 terverifikasi (29 Nov 2026). |
| 15 | のだ/んだ | N4 | N5 (jpnotes N5) | Baris tabel per-sumber: jpnotes N5 (indeks baris 656, 〜のだ/〜んだ); Minna bab 26 (〜んです). Bunpro tidak ditemukan setelah 3 percobaan (29 Nov 2026). |
| 16 | ばかりだ | N3 | N2 (hanabira N2) | Bunpro N3 terverifikasi via pencarian web 29 Nov 2026 (judul halaman "ばかりだ (日本語能力試験 N3) \| Bunpro"; nomor grammar-point tidak tercantum di halaman); hanabira N2 berbeda. v2.0.1: guard diperluas (てばかりいる/います/いた/いました/いて/いない/いれば/てばかりで ikut ditandai). |
| 17 | ばよかった | N4 | N3 (hanabira N3; jpnotes N3) | Baris tabel per-sumber: Minna bab 35 (bentuk 〜ば); hanabira N3; jpnotes N3 (indeks baris 716). Bunpro N4 terverifikasi (29 Nov 2026). |
| 18 | ようと思う | N4 | N3 (hanabira N3/N4) | Baris tabel per-sumber: Minna bab 31 (意向形/〜と思っています); hanabira N3/N4. Bunpro tidak ditemukan (1 percobaan, 29 Nov 2026). |
| 19 | らしい | N4 | N3 (hanabira N3; jpnotes N5) | Baris tabel per-sumber: hanabira N3; jpnotes N5 (indeks baris 821); daftar N4; pola dasar Minna. Bunpro N4 terverifikasi (29 Nov 2026). |
| 20 | わけだ | N3 | N2 (hanabira N2/N3; jpnotes N4) | Bunpro N3 terverifikasi (29 Nov 2026); hanabira N2/N3; jpnotes N4 berbeda. Putusan v2.0.1 mengikuti Bunpro. |
| 21 | とは限らない | N3 | N2 (hanabira N2; jpnotes N3) | Bunpro N3 terverifikasi (29 Nov 2026); jpnotes N3; hanabira N2 berbeda. Putusan v2.0.1 mengikuti Bunpro. |
| 22 | くせに | N3 | N2 (hanabira N2/N3; jpnotes N3) | Riset kedua (v2.0.1 fix1): 7 suara N3 (kanjilibrary, pandaikotoba, practicejlpt, hane-app daftar N3 baris 14, skdesu daftar N3, talktojapan N3) + absen dari daftar N2 JLPTsensei; 3 suara N2 (nihongo-net, learnjapaneseaz, yomimaru N2) berbeda. Bunpro: tidak ada halaman. |
| 23 | うちに | N3 | N2 (hanabira N2/N3; jpnotes N3) | Bunpro N3 terverifikasi (temuan EGM, 29 Nov 2026); riset kedua: 5 suara N3 vs 1 suara N2 (JLPTPass). Putusan v2.0.1 fix1 mengikuti Bunpro. |
| 24 | に決まって | N3 | N2 (hanabira N2; jpnotes N3) | Riset kedua (v2.0.1 fix1): JLPTPass N3 + Nihongo no Mori N3; nihongotojapan N2 + flyjapan N2 berbeda. fix2 (Opus T2): nihongo-net N3 (sumber langsung, terverifikasi) menggantikan kutipan grasp.study; Bunpro N2 (judul halaman terverifikasi fix2) berbeda. Putusan N3 DITUTUP Opus. |
| 25 | 気味 | N3 | N2 (hanabira N2; jpnotes N3) | Riset kedua (v2.0.1 fix1): 4 suara N3 vs 1 suara N2 (cotoacademy). Bunpro: tidak ada halaman. |
| 26 | っぱなし | N3 | N2 (hanabira N2/N3; jpnotes N3) | Riset kedua (v2.0.1 fix1): JLPTsensei daftar N3 hal. 3 baris 97 + Coto N3 + hane-app N3 + grasp.study N3 + pandaikotoba N3; 1 suara N2 (nihongotojapan) + outlier N1 (yomimaru) berbeda. Bunpro: tidak ada halaman. |
| 27 | っぽい | N3 | N2 (hanabira N2; jpnotes N3/N5) | Riset kedua (v2.0.1 fix1): JLPTsensei daftar N3 hal. 3 baris 98 + japanesewithhikari N3 + nihongotojapan N3 + gokugoku N3 + hane-app daftar N3 #139; 1 suara N2 (nihongo-net) berbeda. Bunpro: tidak ada halaman. |
| 28 | なければならない | N5 | N4 (hanabira N4; jpnotes N5) | Opus T1 + riset kedua (v2.0.1 fix2): Minna I Bab 17 ('bentuk harus', sama seperti たり Bab 19) + mayoritas N5 6 vs 2 (JLPTsensei, jpnotes pelajaran 06, nihongotojapan, nihongofree, jlptopencatalogue vs Bunpro N4, hanabira N4). Bunpro N4 berbeda. Putusan v2.0.1 fix2 mengikuti mayoritas + Minna (membatalkan perubahan Workstream A). |
| 29 | ～たり～たり | N5 | N4 (hanabira N4) | Ralat v2.0.1 fix2 (Opus T4): baris indeks 〜たり〜たり (hanabira:N4) level_bundle-nya N4 padahal pola yang sama sudah dipindah ke N5 di fix1 (〜たり〜たりする jpnotes:N5; 〜たり、〜たりします hanabira:N5; Minna I Bab 19). hanabira N4 tetap tercatat di level_sumber sebagai sumber berbeda. |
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

Harus mencetak `bundle != hardest: 29`. Kalau angkanya berubah, daftar
di atas harus diperbarui (tambah baris baru dengan dasarnya, atau
kembalikan baris itu ke level tersulit).

## Catatan

- Ke-29 baris ini semuanya tercakup oleh `tools/check_consistency.py`
  (yang membaca `jlpt/data/level-per-source.csv`): checker memastikan
  `level_bundle` di indeks sama dengan putusan bundle di tabel
  per-sumber untuk tiap pola.
- 92 baris konflik lainnya (121 − 29) mengikuti aturan default:
  `level_bundle` = level tersulit, konflik dicatat di `catatan`.
