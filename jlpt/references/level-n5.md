# Level N5 — Lembar Per Level

**Target paling dasar.** Kanji ~80, kosakata ~800. Acuan: Minna no
Nihongo I bab 1–25. Lembar ini dipakai saat `--level N5`: semua yang di
bawah ini adalah yang BOLEH dipakai; semua yang di
`references/level-n3.md` (N3), di `humanizer-jepang` (N4), dan di
`references/level-n2-n1.md` (N2/N1) adalah yang WAJIB dihapus.

## Yang diizinkan (ringkasan)

- **Bentuk kata kerja dasar:** ます形, ない形, た形, て形, kamus形,
  意向形 (〜ましょう, 〜よう — bentuk ajakan sopan).
- **Bentuk て dasar:** 〜てください, 〜てもいいです, 〜てはいけません,
  〜ています (sedang/keadaan), 〜てから, 〜てすみません.
- **Kata sifat:** い-adjektiva dan な-adjektiva (bentuk kini, lampau,
  negatif); perbandingan 〜より, 〜ほうが, 〜いちばん.
- **Partikel dasar:** は, が, を, に, で, へ, と, から, まで, より,
  も, や, か, ね, よ.
- **Keinginan:** 〜たいです (ingin), 〜てほしいです (minta tolong —
  sebagian daftar menaruhnya di N4; di skill ini diizinkan di N5 hanya
  dalam bentuk 〜てください).
- **Waktu dan urutan:** 〜前に, 〜たことがあります (pengalaman —
  sebagian daftar menaruhnya di N4; kalau ragu, pakai 〜ました).
- **Ajakan dan saran:** 〜ましょう, 〜ませんか, 〜てください.
- **Penanda jumlah dan hitungan:** kata bilangan + counter dasar
  (〜つ, 〜人, 〜枚, 〜本, 〜時, 〜分, 〜円).
- **Pencacahan:** 〜たり〜たり (kadang ... kadang ...; Minna I Bab 19 —
  pindah dari N4 ke N5 di v2.0.1 fix1).
- **Bentuk harus:** 〜なければならない (harus; Minna I Bab 17 —
  kembali dari N4 ke N5 di v2.0.1 fix2).
- **Kalimat:** です/ます, 〜と思います (pendapat sederhana), 〜でしょう
  (dugaan sopan — sebagian daftar menaruhnya di N4; diizinkan di N5
  untuk dugaan cuaca/waktu).

## Yang WAJIB dihapus di target N5 (pola N4)

Daftar ini juga dipakai `scripts/metrik.py --level N5` untuk deteksi
otomatis. Setiap pola di bawah ini diganti dengan padanan N5 (kolom
kanan) atau kalimatnya ditulis ulang.

| Pola N4 | Padanan N5 |
|---|---|
| 〜なくてもいい | 〜なくてもいいです (N4 — skrip menandainya di target N5; putusan tim: ikut Bunpro 171, walau jpnotes pelajaran 06 menaruhnya di N5) |
| 〜てしまう | tulis ulang: 〜てしまいました → 〜ました + とても |
| 〜ておく | dihapus, kalimat ditulis ulang |
| 〜てみる | 〜てみてください → 〜てください (coba dihapus, atau pakai 〜て) |
| 〜てもらう / 〜てあげる / 〜てくれる | 〜てください / 〜ます (siapa melakukan apa dijelaskan dengan kalimat terpisah) |
| 〜かもしれない | 〜と思います |
| 〜はず | 〜と思います / 〜でしょう |
| 〜ようだ | 〜みたいです → 〜と思います / 〜でしょう |
| 〜らしい | 〜そうです (katanya) / 〜と思います |
| 〜たら | 〜とき / 〜てから (kalau syaratnya umum) |
| 〜ば | 〜たら → 〜とき / 〜てから |
| 〜ても | 〜けど / 〜が |
| 〜なら | 〜とき / 〜は |
| 〜かどうか | 〜か (tanya tak langsung sederhana) / tulis ulang |
| 〜という | 〜と (kutipan sederhana) / dihapus |
| 〜んだ / 〜のです | 〜です (penjelasan dihapus, kalimat biasa) |
| 〜おかげで | 〜から / 〜ので → 〜から |
| 〜すぎる | とても〜 / 〜がたくさん |
| 〜やすい / 〜にくい | 〜がかんたんです / 〜がむずかしいです |
| 〜つもり | 〜たいです / 〜ます (rencana ditulis dengan bentuk ます + waktu) |
| 〜ことにする / 〜ことになる | 〜ます / 〜しました (keputusan ditulis sebagai kalimat biasa) |
| 〜ようにする | 〜ます (kebiasaan ditulis dengan 〜ます + いつも) |
| 〜ようと思う | 〜たいです / 〜と思います |
| 〜ようになる / 〜なくなる | 〜できます / 〜できません (kemampuan) |
| 〜ほうがいい | 〜てください |
| 〜たがる | 〜たいです (orang ketiga ditulis dengan 〜と言っています) |
| 〜てほしい | 〜てください |
| 〜てある | 〜ています |
| 〜ずに / 〜ないで | 〜ません (negatif biasa) / 〜ないで → 〜ません |
| 〜ところだ | 〜している / 〜する予定 |
| 〜ばよかった | 〜ませんでした + ざんねんです |

Putusan final (lihat `references/level-per-source.md`): 〜てはいけない
adalah N5 (Bunpro 67; jpnotes pelajaran 05; hanabira menaruhnya di N4
— sumber berbeda) dan TIDAK ditandai skrip di target mana pun.
〜なくてもいい adalah N4 (Bunpro 171; hanabira N4) — skrip menandainya
di target N5; jpnotes pelajaran 06 menaruhnya di N5 dan validasi 1
bilang N5, tetapi putusan tim mengikuti Bunpro.

## Kosakata dan kanji

- Hanya ~80 kanji N5. Kanji di luar itu ditulis hiragana.
- Hanya ~800 kata N5. Cek lewat data yang dibundel:
  `data/vocab-n5-min.csv` (718 kata) atau indeks kosakata gabungan
  `data/vocab-combined-index.csv` (14.995 kata unik).
- Kata yang biasa ditulis hiragana (ほとんど, ぜひ, たくさん, すこし,
  いろいろ, もちろん, たぶん) ditulis hiragana.

## Catatan batas

Batas N5/N4 berbeda antar sumber: Minna I bab 14–25 sudah mengenalkan
beberapa bentuk て yang sebagian daftar golongkan N4 (〜ています,
〜てはいけません, 〜てもいいです). Skill ini mengizinkan bentuk て dasar
itu di N5, dan hanya menandai pola N4 yang jelas (tabel di atas). Kalau
ragu, cek tabel per-sumber (`references/level-per-source.md`); jpnotes
pelajaran 0–17 hanya sumber pendukung (level pelajaran, bukan per pola),
penentunya Bunpro.
