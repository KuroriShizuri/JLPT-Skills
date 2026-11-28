# Detektor vs Indeks Gabungan — Hasil Pemeriksaan (V2 + U1–U5, Ronde 4 + v2.0.1 + fix1)
Dihasilkan oleh `tools/dump_detector_vs_index.py` dari `tools/check_consistency.py` Bagian 9. Setiap entri detektor (semua daftar, Python jlpt + humanizer + Rust) dibandingkan dengan `level_bundle` di `jlpt/data/grammar/grammar-index-combined.csv` (993 baris).
## Ringkasan
- Entri detektor unik dicek: **120** (per berkas: jlpt 120, humanizer 86, Rust 120)
- Cocok dengan indeks: **107**
- Tanpa baris indeks (info, bukan mismatch): **13**
- Kecocokan longgar (pola detektor terkandung dalam pola indeks, mis. `てみる` dalam `Verb てみる`): **53**
- Mismatch yang belum terselesaikan: **0**

Metode: kecocokan exact (setelah normalisasi spasi/tilde/～ awal) dulu; kalau tidak ada, kecocokan longgar (pola detektor terkandung dalam pola indeks). Arah sebaliknya TIDAK dipakai (menghasilkan cocok palsu, mis. `てほしい` cocok ke `〜ほしい` atau `たらいいのに` cocok ke `〜たら`). Label cocok kalau ada di `level_bundle` baris exact ATAU longgar. Bentuk kuno/slang dilewati (indeks hanya memuat pola JLPT); bentuk turunan (DERIVED) dilewati (diverifikasi terhadap pola dasarnya di Bagian 3 checker); kata N3+ (N3PLUS_WORDS) dilewati (kosakata, bukan pola tata bahasa).

## Putusan V2 (pola yang labelnya pernah berbeda dari indeks)
Setiap baris: pola | label detektor (akhir) | level_bundle indeks | putusan + dasar.
- **にあたって** — detektor N2; indeks N2 (jpnotes). Dipindah N1 → N2 (V2). Data lokal tegas: baris indeks jpnotes N2.
- **に先立って** — detektor N2; indeks N2 (jpnotes). Dipindah N1 → N2 (V2). Data lokal tegas: baris indeks jpnotes N2.
- **ねばならない** — detektor N2; indeks N2 (hanabira, baris 644). Dipindah N1 → N2 (V2). Opus menduga N2 [Belum terverifikasi]; data lokal (hanabira N2) mendukung N2.
- **にかけて** — detektor N3; indeks N2/N3/N2 (campuran). Dipindah N2 → N3 (V2). Indeks punya 3 baris (N2, N3, N2); N3 didukung salah satu baris; label N3 dipakai.
- **せいか** — detektor N2→N3; indeks N3. Dipindah N2 → N3 (V2). Indeks N3.
- **かと思うと, つつある, ないわけにはいかない, にわたって, ものではない, ものなら, 一方だ, 次第** — detektor N2; indeks N2. Dipindah N3 → N2 (V2, 8 pola). Indeks bundle N2 untuk semuanya (level tersulit dari sumber yang berbeda). v2.0.1: とは限らない dan わけだ dipindah ke N3 (Bunpro N3 terverifikasi); v2.0.1 fix1: くせに, うちに, に決まって, 気味, っぱなし, っぽい dipindah ke N3 (riset kedua) — lihat entri baru di bawah.
- **とは限らない** — detektor N3; indeks N2 (hanabira) → N3 (putusan). Dipindah N2 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'とは限らない (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); jpnotes N3; hanabira N2 berbeda. Detektor + indeks bundle diubah ke N3.
- **わけだ** — detektor N3; indeks N2 (hanabira) → N3 (putusan). Dipindah N2 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'わけだ (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); hanabira N2/N3; jpnotes N4. Detektor + indeks bundle diubah ke N3.
- **てしかたがない / てしょうがない** — detektor N2; indeks N2 (jpnotes) → N2 (putusan). Dipindah N3 → N2 (v2.0.1). Bunpro N2 TERVERIFIKASI via point てしょうがない (judul halaman 'てしょうがない (JLPT N2) | Bunpro', pencarian web 29 Nov 2026); jpnotes N2; JLPTsensei N3 (halaman khusus, terverifikasi fix2) + edewakaru/Tomoshi N3 berbeda — putusan N2 BERTAHAN (Opus T3; Bunpro menang bila sumber berbeda). Detektor + baris tabel + indeks bundle diubah ke N2. Entri batang てしかたが/てしょうが ditambahkan (bentuk sopan てしかたがありません/てしょうがありません; guard: lewati bila diikuti 'ない', supaya bentuk polos tidak terhitung ganda).
- **なければならない** — detektor — (tidak ada; pola N5 tidak dideteksi); indeks N5 (jpnotes) → N5 (putusan). Dipindah N4 → N5 (v2.0.1 fix2, membatalkan perubahan v2.0.1 A). Opus T1: Minna I Bab 17 ('bentuk harus', sama seperti たり Bab 19) + mayoritas N5 6 vs 2 (JLPTsensei; jpnotes pelajaran 06; nihongotojapan; nihongofree; jlptopencatalogue vs Bunpro N4 + hanabira N4). Detektor (2 entri N4 dihapus, jlpt + Rust) + baris tabel + indeks bundle dikembalikan ke N5.
- **ところだ** — detektor N4; indeks N4 (jpnotes, baris 398). Dipindah N3 → N4 (V2) + baris tabel (putusan N4). Indeks jpnotes N4. Riset kedua (v2.0.1 fix1) mempertahankan N4: mayoritas N4 + DoJG Basic hal. 496; NihongoShark: merentang N4/N3 menurut fungsi; JLPTPass N3 berbeda; Minna Bab 31 BUKAN ところだ (isi Bab 31 diperiksa).
- **ずに** — detektor N3; indeks N3 (hanabira + jpnotes, baris 163). Dipindah N4 → N3 (V6) + baris tabel (putusan N3).
- **てみる** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 40). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1).
- **てほしい** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, hanabira N4 + Minna bab 13). Indeks "Verb て ほしい" bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1).
- **らしい** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1).
- **おかげで** — detektor N3; indeks N3 (indeks) → N3 (putusan). Dipindah N4 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'おかげで (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); hanabira N3 + jpnotes N3 sepakat. Detektor + baris tabel + indeks bundle diubah ke N3.
- **ようと思う** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 31). Indeks bundle diubah ke N4.
- **ばよかった** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 35 bentuk 〜ば). Indeks bundle diubah ke N4. Entri N4 baru (sebelumnya hanya di catatan ばいいのに). Bunpro N4 terverifikasi (v2.0.1).
- **ても** — detektor N4; indeks N3 (indeks) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4). Dasar N4: jpnotes N4 (pelajaran 30, yang mengajarkan 〜ても) + hanabira N4 (〜てもいい); hanabira N3 (〜ても polos) berbeda. Bunpro: halaman grammar-point tidak ditemukan setelah 3 percobaan (v2.0.1).
- **たら** — detektor N4; indeks N4 (Bunpro) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4). Bunpro N4 TERVERIFIKASI (judul halaman "たら (日本語能力試験 N4) | Bunpro", pencarian web 29 Nov 2026); jpnotes N5 adalah level pelajaran (09–10); hanabira tidak punya entri 〜たら polos, tapi tiga pola N4 dibangun di atasnya (〜たらいい, 〜たらどうですか, 〜たらいかがですか).
- **たがる** — detektor N4; indeks N5 (jpnotes) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4). Baris gabungan "〜たい / 〜たがる / 〜ほしい" dipecah jadi 3 baris; 〜たがる bundle N4. hanabira tidak punya entri; Minna 1–50 tidak mengajarkan 〜たがる — dasar terlemah di antara 10 baris U1. Bunpro N4 terverifikasi (v2.0.1) — memperkuat putusan.
- **たり** — detektor N5; indeks N5 (jpnotes, baris 233) → N5 (putusan). Dipindah N4 → N5 (v2.0.1 fix1). Minna I Bab 19 + 3 label N5 (hane-app, japanesewithhikari, nihongojouzu); 1 suara N4 (nihongotojapan) kalah. Baris tabel + indeks bundle diubah ke N5; entri detektor dihapus dari N4_PATTERNS (jlpt + Rust); guard_tari dihapus. Bunpro tidak ditemukan setelah 3 percobaan (v2.0.1); たり～たりする ada di indeks Grammar Library Bunpro tanpa label level. v2.0.1 fix2 (Opus T4): baris indeks 〜たり〜たり (hanabira N4, baris 231) level_bundle-nya diubah ke N5 — inkonsistensi lama selesai.
- **なら** — detektor N4; indeks N5 (jpnotes, baris 522) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 35). Bunpro N4 terverifikasi (v2.0.1).
- **んだ** — detektor N4; indeks N5 (jpnotes, baris 656) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 26 〜んです). Bunpro tidak ditemukan setelah 3 percobaan (v2.0.1). Riset kedua (v2.0.1 fix1) mempertahankan N4 (makna penjelas): Minna II Bab 26 terkonfirmasi; NihongoShark N4; fungsi kesimpulan-dari-fakta (N2) adalah makna berbeda.
- **がち** — detektor N3; indeks N2 (hanabira) + N3 (jpnotes, がちだ). Detektor tetap N3. Indeks punya dua baris: "～がち" hanabira N2 dan "〜がちだ" jpnotes N3 (pelajaran 42 N3) — N3 didukung baris jpnotes.
- **ばかりだ** — detektor N3; indeks N2 (hanabira) → N3 (putusan). Detektor tetap N3 + baris tabel (putusan N3). Bunpro N3 TERVERIFIKASI (judul halaman "ばかりだ (日本語能力試験 N3) | Bunpro", pencarian web 29 Nov 2026; nomor grammar-point tidak tercantum). hanabira N2 berbeda. Indeks bundle diubah ke N3. Guard ronde 4 (U2): detektor hanya menandai Verb-て + ばかりだ (言ってばかりだ); 〜たばかり dan Nばかり (雨ばかりだ) tidak ditandai — makna N4 yang tidak bisa dibedakan dari kata benda + ばかりだ. v2.0.1: guard diperluas — てばかりいる/います/いた/いました/いて/いない/いれば/てばかりで ikut ditandai; bentuk kamus + ばかりだ tidak terdeteksi.
- **ないで** — detektor N4; indeks N3 (hanabira) → N4 (putusan). Detektor tetap N4 + baris tabel (putusan N4, Minna bab 34). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi via pengumuman resmi (v2.0.1).
- **くせに** — detektor N3; indeks N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: 7 suara N3 + absen dari daftar N2 JLPTsensei; 3 suara N2 berbeda. Detektor + indeks bundle diubah ke N3. Dugaan Opus (N3) kini didukung riset kedua.
- **うちに** — detektor N3; indeks N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Bunpro N3 TERVERIFIKASI (temuan EGM, judul halaman 'うちに (JLPT N3) | Bunpro'); riset kedua: 5 suara N3 vs 1 suara N2 (JLPTPass). Detektor + indeks bundle diubah ke N3.
- **に決まって** — detektor N3; indeks N2 (hanabira N2; jpnotes N3) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTPass N3 + Nihongo no Mori N3; nihongotojapan N2 + flyjapan N2 berbeda. fix2 (Opus T2): nihongo-net N3 (sumber langsung, terverifikasi) menggantikan kutipan grasp.study; Bunpro N2 (judul halaman terverifikasi fix2) berbeda. Putusan N3 DITUTUP Opus. Detektor + indeks bundle diubah ke N3.
- **気味** — detektor N3; indeks N2 (hanabira N2; jpnotes N3) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: 4 suara N3 vs 1 suara N2 (cotoacademy). Detektor + indeks bundle diubah ke N3.
- **っぱなし** — detektor N3; indeks N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTsensei daftar N3 hal. 3 baris 97 + Coto N3 + hane-app N3 + grasp.study N3 + pandaikotoba N3; 1 suara N2 (nihongotojapan) + outlier N1 (yomimaru) berbeda. Detektor + indeks bundle diubah ke N3.
- **っぽい** — detektor N3; indeks N2 (hanabira N2; jpnotes N3/N5) → N3 (putusan). Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTsensei daftar N3 hal. 3 baris 98 + japanesewithhikari N3 + nihongotojapan N3 + gokugoku N3 + hane-app daftar N3 #139; 1 suara N2 (nihongo-net) berbeda. Detektor + indeks bundle diubah ke N3.
- **ものか** — detektor N2; indeks N2 (jpnotes, "〜ないものか"). Detektor N2 = indeks N2. Dugaan Opus (N2) cocok dengan data lokal. Bukan N1 — label "(N1)" di brief awal salah; kode menaruhnya di N2_PATTERNS.
- **ものではない** — detektor N2; indeks N2 (hanabira, baris 779). Pola mandiri N2, BUKAN turunan ものだ (N3). Dihapus dari DERIVED checker ronde 3 — sebelumnya memaksa label N3 dan menimbulkan mismatch palsu.
- **ものです** — detektor N3; indeks N4 (baris perbandingan, BUKAN pola). Bentuk turunan ものだ (N3). Baris indeks yang cocok ("形式名词收尾对比", jpnotes N4) adalah tabel perbandingan, bukan pola — dicocokkan palsu. Dilewati di Bagian 9 (DERIVED).

## Entri tanpa baris indeks (info)
Pola-pola ini tidak punya baris sendiri di indeks gabungan (hanabira + jpnotes). Bukan mismatch — dasarnya bukan sumber indeks, atau bentuk turunan tanpa baris sendiri.
- `させぬ` (N2)
- `たらいいのに` (N3)
- `にすぎない` (N3)
- `ばいいのに` (N3)
- `ばかりいた` (N3)
- `ばかりいて` (N3)
- `ばかりいない` (N3)
- `ばかりいました` (N3)
- `ばかりいます` (N3)
- `ばかりいる` (N3)
- `ばかりいれば` (N3)
- `べし` (N1)
- `んとする` (N1)

## Entri dengan kecocokan longgar
Entri-entri ini tidak punya baris indeks yang sama persis (setelah normalisasi) — labelnya dicocokkan dengan baris indeks yang MENGANDUNG pola detektor. Daftar ini ditampilkan penuh supaya kecocokan longgar tidak menyembunyikan mismatch yang sebenarnya (permintaan validasi ronde 4). Jumlah di sini adalah entri UNIK; checker menghitung 144 kecocokan longgar di tiga berkas (jlpt + humanizer + Rust).
- `かたがた` (N1) → Noun かたがた [N1]
- `かと思うと` (N2) → 〜と思うと／〜かと思うと [N2]
- `こそすれ` (N1) → Noun こそすれ [N1]
- `ことになる` (N4) → ことにする vs ことになる 对比 [N4]; Verb る ことになる [N4]; Verb ない ことになる [N4]
- `ざるを得ない` (N2) → Verb ざるを得ない [N2]
- `せいか` (N3) → 〜せいで / 〜せいか [N3]
- `せいで` (N3) → 〜せいで / 〜せいか [N3]
- `つもり` (N4) → Verb つもり [N4]; ～つもりだ [N1]; ～つもりで [N1]; ～つもりでした [N3]
- `てあげる` (N4) → Verb てあげる [N4]
- `てある` (N4) → Verb て ある [N4]; ている / てある / ておく / てしまう 四者対比 [N3]; ておく・てある 常见错误 [N4]
- `ておく` (N4) → ている / てある / ておく / てしまう 四者対比 [N3]; Verb ておく [N4]; ておく・てある 常见错误 [N4]
- `てくれる` (N4) → Verb て くれる [N4]
- `てこそ` (N2) → Verb てこそ [N2]
- `てしかたがない` (N2) → 〜てしょうがない / てしかたがない [N2]
- `てしまう` (N4) → ている / てある / ておく / てしまう 四者対比 [N3]; Verb てしまう [N4]
- `てしょうがない` (N2) → 〜てしょうがない / てしかたがない [N2]
- `てほしい` (N4) → Verb て ほしい [N4]
- `てみる` (N4) → Verb てみる [N4]; 〜てみると / 〜てみたら [N3]
- `ても` (N4) → 〜それにしても [N2]; たとえ〜ても／たとえ〜でも [N2]; ～ても/でも [N4]; ～てもいい [N4]
- `てもらう` (N4) → Verb て もらう [N4]
- `てやまない` (N1) → Verb てやまない [N1]
- `という` (N4) → 〜かというと／〜かといえば [N1]; Verb てからというもの [N1]; Noun という Noun [N1]; A というか B というか [N1]
- `と相まって` (N1) → Noun と相まって [N1]
- `ないまでも` (N1) → Verb ないまでも [N1]
- `ならでは` (N1) → Noun + ならでは [N1]
- `なり` (N1) → な-Adjective に なります [N5]; ～なら～なりに [N1]; Verbる なり [N1]; Noun なりとも [N1]
- `にあたって` (N2) → 〜にあたって/にあたり [N2]
- `にくい` (N4) → Verb にくい [N4]
- `にわたって` (N2) → 〜にわたって / 〜にわたる [N2]
- `に伴って` (N3) → 〜に伴い / 〜に伴って [N3]
- `に先立って` (N2) → 〜に先立って/に先立ち [N2]
- `に決まって` (N3) → ～に決まっている [N3]
- `はず` (N4) → 〜はずがない [N2]; ～はずだ [N3]; 形式名词收尾对比：こと・の・という・ところ・はず・わけ・もの [N4]
- `ばかりで` (N3) → 〜ばかりか / 〜ばかりでなく [N3]
- `べからざる` (N1) → Verbる べからざる Noun [N1]; 〜べからず／〜べからざる [N1]
- `べからず` (N1) → 〜べからず／〜べからざる [N1]
- `べく` (N1) → Verbる べく [N1]; Verbる べくもない [N1]
- `ほうがいい` (N4) → Verb たほうがいい [N4]; Verb ないほうがいい [N4]
- `まじき` (N1) → Noun にあるまじき Noun [N1]
- `ものか` (N2) → どうにか～ないものか [N2]; 〜ないものか [N2]; 〜ものか / 〜もんか [N2]
- `ものの` (N2) → 〜とはいうものの [N1]; ～ものの、～ [N2]
- `やすい` (N4) → Verb やすい [N4]
- `や否や` (N1) → Verbる や否や [N1]
- `ようがない` (N1) → 〜ようがない / 〜ようもない [N1]
- `ようだ` (N4) → 〜かのようだ / 〜かのように [N2]; 〜ようだ / 〜ように [N4]
- `ようと思う` (N4) → つもり vs 予定 vs ようと思う 比较表 [N5]; Verb ようと思う [N4]
- `ようにする` (N4) → 〜ようにする/なる 相关表达汇总 [N4]
- `ようになる` (N4) → Verb ようになる [N4]
- `わけがない` (N2) → 〜わけがない / わけではない / わけにはいかない [N2]
- `をめぐって` (N2) → Noun を めぐって [N2]
- `をもって` (N1) → Noun をもって [N1]
- `をよそに` (N1) → Noun をよそに [N1]
- `んだ` (N4) → ～ずにすんだ [N1]; Noun でなくてなんだろう [N1]; Noun+のいかんだ [N1]; 〜のだ / 〜んだ [N4]

## Tabel rinci (semua entri)
| pola | label detektor | status | baris indeks (level_bundle) |
|---|---|---|---|
| うちに | N3 | OK | ～うちに [N3] |
| おかげで | N3 | OK | ～おかげで [N3] |
| おそれがある | N3 | OK | 〜おそれがある [N3] |
| かたがた | N1 | OK | Noun かたがた [N1] |
| かと思うと | N2 | OK | 〜と思うと／〜かと思うと [N2] |
| かどうか | N4 | OK | ～かどうか [N4] |
| かねない | N2 | OK | ～かねない [N2] |
| かねる | N2 | OK | ～かねる [N2] |
| かもしれない | N4 | OK | ～かもしれない [N4] |
| がち | N3 | OK | ～がち [N2] |
| くせに | N3 | OK | ～くせに [N3] |
| こそ | N3 | OK | ～こそ [N3] |
| こそすれ | N1 | OK | Noun こそすれ [N1] |
| ことにする | N4 | OK | 〜ことにする [N4] |
| ことになる | N4 | OK | ことにする vs ことになる 对比 [N4]; Verb る ことになる [N4]; Verb ない ことになる [N4] |
| さえ | N3 | OK | ～さえ [N3] |
| さえ〜ば | N3 | OK | ～さえ～ば [N3] |
| させぬ | N2 | INFO (tanpa baris indeks) |  |
| ざるを得ない | N2 | OK | Verb ざるを得ない [N2] |
| すぎる | N4 | OK | ～すぎる [N4] |
| ずに | N3 | OK | ～ずに [N3] |
| ずにはいられない | N3 | OK | ～ずにはいられない [N3] |
| せいか | N3 | OK | 〜せいで / 〜せいか [N3] |
| せいで | N3 | OK | 〜せいで / 〜せいか [N3] |
| たがる | N4 | OK | 〜たがる [N4] |
| たら | N4 | OK | 〜たら [N4] |
| たらいいのに | N3 | INFO (tanpa baris indeks) |  |
| っぱなし | N3 | OK | ～っぱなし [N3] |
| っぽい | N3 | OK | ～っぽい [N3] |
| ついでに | N3 | OK | ～ついでに [N3] |
| つつある | N2 | OK | ～つつある [N2] |
| つもり | N4 | OK | Verb つもり [N4]; ～つもりだ [N1]; ～つもりで [N1]; ～つもりでした [N3] |
| てあげる | N4 | OK | Verb てあげる [N4] |
| てある | N4 | OK | Verb て ある [N4]; ている / てある / ておく / てしまう 四者対比 [N3]; ておく・てある 常见错误 [N4] |
| ておく | N4 | OK | ている / てある / ておく / てしまう 四者対比 [N3]; Verb ておく [N4]; ておく・てある 常见错误 [N4] |
| てくれる | N4 | OK | Verb て くれる [N4] |
| てこそ | N2 | OK | Verb てこそ [N2] |
| てしかたがない | N2 | OK | 〜てしょうがない / てしかたがない [N2] |
| てしまう | N4 | OK | ている / てある / ておく / てしまう 四者対比 [N3]; Verb てしまう [N4] |
| てしょうがない | N2 | OK | 〜てしょうがない / てしかたがない [N2] |
| てたまらない | N2 | OK | 〜てたまらない [N2] |
| てほしい | N4 | OK | Verb て ほしい [N4] |
| てみる | N4 | OK | Verb てみる [N4]; 〜てみると / 〜てみたら [N3] |
| ても | N4 | OK | 〜それにしても [N2]; たとえ〜ても／たとえ〜でも [N2]; ～ても/でも [N4]; ～てもいい [N4] |
| てもらう | N4 | OK | Verb て もらう [N4] |
| てやまない | N1 | OK | Verb てやまない [N1] |
| という | N4 | OK | 〜かというと／〜かといえば [N1]; Verb てからというもの [N1]; Noun という Noun [N1]; A というか B というか [N1] |
| といえども | N1 | OK | ～といえども [N1] |
| ところだ | N4 | OK | 〜ところだ [N4] |
| とはいえ | N1 | OK | ～とはいえ [N1] |
| とは限らない | N3 | OK | ～とは限らない [N3] |
| と相まって | N1 | OK | Noun と相まって [N1] |
| ないで | N4 | OK | ～ないで [N4] |
| ないまでも | N1 | OK | Verb ないまでも [N1] |
| ないわけにはいかない | N2 | OK | 〜ないわけにはいかない [N2] |
| なくてもいい | N4 | OK | ～なくてもいい [N4] |
| なら | N4 | OK | 〜なら [N4] |
| ならでは | N1 | OK | Noun + ならでは [N1] |
| なり | N1 | OK | な-Adjective に なります [N5]; ～なら～なりに [N1]; Verbる なり [N1]; Noun なりとも [N1] |
| にあたって | N2 | OK | 〜にあたって/にあたり [N2] |
| にかけて | N3 | OK | 〜にかけて [N3] |
| にくい | N4 | OK | Verb にくい [N4] |
| にすぎない | N3 | INFO (tanpa baris indeks) |  |
| にもかかわらず | N2 | OK | ～にもかかわらず [N2] |
| にわたって | N2 | OK | 〜にわたって / 〜にわたる [N2] |
| に伴って | N3 | OK | 〜に伴い / 〜に伴って [N3] |
| に先立って | N2 | OK | 〜に先立って/に先立ち [N2] |
| に応じて | N2 | OK | ～に応じて [N2] |
| に決まって | N3 | OK | ～に決まっている [N3] |
| に違いない | N3 | OK | 〜に違いない [N3] |
| に際して | N2 | OK | ～に際して [N2] |
| ねばならない | N2 | OK | ～ねばならない [N2] |
| のです | N4 | OK | ～のです [N4] |
| はず | N4 | OK | 〜はずがない [N2]; ～はずだ [N3]; 形式名词收尾对比：こと・の・という・ところ・はず・わけ・もの [N4] |
| はずがない | N2 | OK | 〜はずがない [N2] |
| ばいいのに | N3 | INFO (tanpa baris indeks) |  |
| ばかりいた | N3 | INFO (tanpa baris indeks) |  |
| ばかりいて | N3 | INFO (tanpa baris indeks) |  |
| ばかりいない | N3 | INFO (tanpa baris indeks) |  |
| ばかりいました | N3 | INFO (tanpa baris indeks) |  |
| ばかりいます | N3 | INFO (tanpa baris indeks) |  |
| ばかりいる | N3 | INFO (tanpa baris indeks) |  |
| ばかりいれば | N3 | INFO (tanpa baris indeks) |  |
| ばかりだ | N3 | OK | ～ばかりだ [N3] |
| ばかりで | N3 | OK | 〜ばかりか / 〜ばかりでなく [N3] |
| ばよかった | N4 | OK | ～ばよかった [N4] |
| べからざる | N1 | OK | Verbる べからざる Noun [N1]; 〜べからず／〜べからざる [N1] |
| べからず | N1 | OK | 〜べからず／〜べからざる [N1] |
| べく | N1 | OK | Verbる べく [N1]; Verbる べくもない [N1] |
| べし | N1 | INFO (tanpa baris indeks) |  |
| ほうがいい | N4 | OK | Verb たほうがいい [N4]; Verb ないほうがいい [N4] |
| まじき | N1 | OK | Noun にあるまじき Noun [N1] |
| ものか | N2 | OK | どうにか～ないものか [N2]; 〜ないものか [N2]; 〜ものか / 〜もんか [N2] |
| ものだ | N3 | OK | ～ものだ [N3] |
| ものではない | N2 | OK | ～ものではない [N2] |
| ものなら | N2 | OK | ～ものなら [N2] |
| ものの | N2 | OK | 〜とはいうものの [N1]; ～ものの、～ [N2] |
| やすい | N4 | OK | Verb やすい [N4] |
| や否や | N1 | OK | Verbる や否や [N1] |
| ようがない | N1 | OK | 〜ようがない / 〜ようもない [N1] |
| ようだ | N4 | OK | 〜かのようだ / 〜かのように [N2]; 〜ようだ / 〜ように [N4] |
| ようとする | N3 | OK | 〜ようとする [N3] |
| ようと思う | N4 | OK | つもり vs 予定 vs ようと思う 比较表 [N5]; Verb ようと思う [N4] |
| ようにする | N4 | OK | 〜ようにする/なる 相关表达汇总 [N4] |
| ようになる | N4 | OK | Verb ようになる [N4] |
| らしい | N4 | OK | ～らしい [N4] |
| わけがない | N2 | OK | 〜わけがない / わけではない / わけにはいかない [N2] |
| わけだ | N3 | OK | ～わけだ [N3] |
| をきっかけに | N2 | OK | ～をきっかけに [N2] |
| をめぐって | N2 | OK | Noun を めぐって [N2] |
| をもって | N1 | OK | Noun をもって [N1] |
| をよそに | N1 | OK | Noun をよそに [N1] |
| を問わず | N2 | OK | ～を問わず [N2] |
| んがため | N1 | OK | 〜んがため [N1] |
| んだ | N4 | OK | ～ずにすんだ [N1]; Noun でなくてなんだろう [N1]; Noun+のいかんだ [N1]; 〜のだ / 〜んだ [N4] |
| んとする | N1 | INFO (tanpa baris indeks) |  |
| んばかり | N1 | OK | 〜んばかり [N1] |
| 一方だ | N2 | OK | ～一方だ [N2] |
| 次第 | N2 | OK | ～次第 [N2] |
| 気味 | N3 | OK | ～気味 [N3] |
