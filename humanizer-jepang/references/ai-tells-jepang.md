# Katalog Tell AI dalam Bahasa Jepang

Tell AI adalah pola yang membuat teks Jepang langsung terbaca sebagai
keluaran model. Katalog ini dipakai pada Langkah 4 skill. Setiap butir
disertai contoh dan perbaikannya.

## A. Tell level (paling fatal untuk pembelajar N4)

### A1. Pola N3+ di tengah teks N4
Satu pola N3 (〜ざるを得ない, 〜かねる, 〜ものだ) di tengah teks N4 sudah
cukup menjadi penanda. Perbaiki dengan daftar padanan N4 di
`jlpt-n3plus-flags.md`.

### A2. Kosakata dan kanji di atas level
AI menulis 曖昧, 妥協, 矛盾, 実施する, 検討する. Pembelajar N4 menulis
はっきりしない, ゆずる, 合わない, する, 考える. AI juga menulis 殆ど,
是非, 沢山 dalam kanji; orang Jepang biasa menulis ほとんど, ぜひ,
たくさん dalam hiragana.

### A3. Keigo yang terlalu sempurna
AI memakai お〜になる, 〜させていただく, ご〜 di mana-mana. Pembelajar N4
memakai です/ます biasa. Keigo berat hanya dipakai kalau situasi memang
formal dan lawan bicaranya memang lebih tinggi.

## B. Tell struktur kalimat

### B1. です/ます yang monoton
Semua kalimat berakhiran です/ます dengan panjang yang sama. Manusia
mencampur: bentuk kamus di klausa tengah, 〜んだ/のです, 〜でしょう,
dan partikel akhir ね, よ, かな.

### B2. Kalimat panjang yang seimbang sempurna
Kalimat 60+ karakter dengan tiga klausa 〜て yang tersusun rapi.
Manusia memecahnya menjadi dua atau tiga kalimat, dan kadang kalimatnya
agak berantakan.

### B3. Nominalisasi こと/もの yang menumpuk
〜することが大切です di setiap kalimat. Ganti dengan kata kerja langsung:
〜するのが大切です, 〜したほうがいい, atau kalimat aktif.

### B4. 私は yang berlebihan
AI menerjemahkan "I" di setiap kalimat. Bahasa Jepang menghilangkan subjek
kalau sudah jelas. Hapus 私は kecuali untuk kontras atau penekanan.

### B5. Kata penghubung formal di setiap awal kalimat
さらに, そのため, したがって, つまり, また di setiap awal kalimat.
Ganti dengan でも, それから, だから, それで, atau hapus penghubungnya.
Maksimal satu penghubung formal per paragraf.

### B6. Pola "semuanya tiga" (daftar tiga butir yang seragam)
A、B、そしてC dengan bentuk yang persis sejajar di setiap paragraf.
Manusia lebih sering menulis dua butir, atau empat butir yang tidak sejajar,
atau memecah daftar menjadi kalimat terpisah.

## C. Tell terjemahan harfiah (kalke)

### C1. Struktur Indonesia/Inggris yang diterjemahkan kata per kata
- "saya mempunyai..." → 私は〜を持っています. Lebih alami: 〜があります.
- "hal ini menunjukkan bahwa..." → これは〜を示しています. Lebih alami:
  〜ということです / 〜と思います.
- "dalam rangka..." → 〜のために (lebih alami dari 〜の目的で).
- "berdasarkan..." → 〜に基づいて (N3!) — ganti: 〜を見て / 〜から.
- "dengan cara..." → 〜の方法で — lebih alami: 〜て / 〜ことで.

### C2. Kata kerja "melakukan" yang kosong
〜を行う di mana-mana (実施する, 検討を行う). Pembelajar N4 memakai kata
kerja langsung: する, やる, 行う saja.

### C3. Urutan waktu-tempat yang terlalu eksplisit
AI menulis 私は昨日学校で友達と本を読みました dengan semua unsur
(waktu-tempat-teman) lengkap di setiap kalimat. Manusia menghilangkan unsur
yang sudah jelas dari konteks.

## D. Tell kosakata dan gaya

### D1. 非常に / とても yang berlebihan
AI memakai 非常に, とても, すごく di setiap kalimat penekanan. Manusia
memakai sekali-sekali, atau memakai kata kerja yang sudah kuat maknanya.

### D2. Kata serapan yang tidak perlu
AI memakai katakana untuk kata yang punya padanan Jepang umum di N4
(misalnya コミュニケーション untuk 話し合い). Pakai kata Jepang kalau ada.

### D3. 〜である dalam esai
AI memakai 〜である (gaya tulisan formal) di esai mahasiswa. Pembelajar N4
memakai です/ます. 〜である hanya untuk laporan sangat formal — dan kalau
dipakai, konsisten, jangan dicampur dengan です/ます.

### D4. Tidak ada partikel akhir kalimat
Tidak ada satu pun ね, よ, かな, さ, な, んだ dalam seluruh teks. Teks
manusia — bahkan esai formal — sesekali punya ね atau よ di kalimat
yang menekankan, atau 〜と思う di akhir pendapat.

### D5. Tidak ada pengulangan kecil dan perbaikan diri
Manusia mengulang kata, memperbaiki ucapannya sendiri (〜というか、〜じゃなくて),
dan memakai まあ, えっと, あの dalam dialog. AI tidak pernah ragu.

## E. Tell yang BUKAN tell

Jangan memperbaiki hal-hal berikut — ini justru penanda manusia:

- Kesalahan kecil yang konsisten (misalnya partikel が/を yang sesekali
  tertukar) — biarkan, kecuali tugasnya memang menuntut tanpa kesalahan.
- Kalimat yang agak berantakan tetapi maknanya jelas.
- Pengulangan kata yang sama di kalimat berdekatan.
- Kalimat pendek yang berdiri sendiri sebagai penekanan.
- Campuran bentuk sopan dan bentuk biasa di dalam satu paragraf (selama
  akhir kalimat esai tetap konsisten です/ます).

### E1. Tanda manusia yang DIPERTAHANKAN (anti-tell yourbright)

Diukur dari 1.105 artikel manusia vs 1.105 artikel Claude, topik sama:

- Variasi panjang kalimat yang lebar (sent_len_cv manusia 0,81 vs AI
  0,55) — ritme tidak seragam adalah penanda manusia terkuat.
- Kalimat pendek tanpa koma (comma_per_sent manusia 0,0 vs AI 1,0).
- Period density rendah (period_per_1k manusia 12,0 vs AI 19,5) —
  kalimat panjang berirama, bukan kalimat pendek yang seragam.
- Hiragana ratio rendah (manusia 0,30 vs AI 0,48) — kanji dipakai
  wajar, bukan dihindari. Arah jumlah kanji tergantung genre — bukan
  tell sendirian.
- 1–2 taigen-dome (体言止め) per paragraf — dianjurkan yourbright untuk
  ritme; baru 3+ beruntun yang jadi tell (JA-AI-39).
- 「…」 (tiga titik) — manusia memakainya LEBIH sering; jangan ditandai.
- Detail konkret yang ganjil, perasaan yang tidak terselesaikan, digresi
  nyata, koreksi diri, campuran 敬体/常体 yang disengaja, variasi panjang
  kalimat — semua ini DIPERTAHANKAN saat rewrite (lihat SKILL.md
  Langkah 4).

### E2. Satu tell saja bukan bukti (prinsip pack, tqkqt0)

Tidak satu pun dari berikut ini — SENDIRIAN — adalah bukti teks AI:

- Teks yang tata bahasanya benar.
- Campuran 敬体/常体 saja.
- Satu konektor formulaik saja.
- Satu dash saja (di skill ini dash sudah dilarang keras).
- Satu kalimat pendek saja.
- Tidak ada sumber saja.
- Format yang rapi saja (bullet/heading/bold yang rapi adalah artefak
  pengumpulan, bukan sidik jari linguistik — JA-AI-13, perseptual bukan
  linguistik, jangan hitung sendirian).
- Istilah dalam tanda kutip saja.
- Densitas です/ます saja — B1 soal MONOTONI (akhiran yang sama
  berulang), bukan densitas; blog manusia justru lebih padat です/ます.

Prinsip pack: satu tell tidak berarti apa-apa; sekumpulan tell adalah
pengakuan. Nilai selalu paketnya, bukan butirnya.

## F. Taksonomi naturalness (adopsi geonwoo + tqkqt0 + gonta223 + yourbright)

Bagian ini adalah **satu-satunya definisi ID taksonomi** di skill ini.
ID-ID di bawah dipakai persis sama di: flowchart ringkas `SKILL.md`,
penjelasan temuan `scripts/metrik.py` (bagian naturalness), dan (nanti)
flowchart penuh `docs/flowchart.md`. Jangan buat ID lain — pakai yang di
sini. Temuan LEVEL (pola di atas target dari `metrik.py`) bukan taksonomi:
kategorinya adalah `LEVEL` + level polanya (mis. `LEVEL-N3` untuk pola N3
di teks N4). **JA-CV bukan ID pola** — itu temuan metrik ritme (lihat §F5).

Diadopsi dari repo `geonwoo-jeong/japanese-humanizer` (MIT; salinan mentah
di `~/workspace/jlpt-scrape-full/geonwoo-japanese-humanizer/`, atribusi
lengkap di `references/sources.md` bagian 4). Yang diambil: taksonomi
(`taxonomy.md`), resep cepat (`quick-rules.md`), sistem prioritas P1/P2/P3
+ `rewrite_priority_score`, dan daftar bukti (`evidence.md`). Yang TIDAK
diambil: kemasan plugin Claude Code/Codex/Cursor/skills.sh (distribusi
mereka) dan skrip Node-nya — skrip itu hanya DIBACA, idenya ditulis ulang
sebagai pencocokan Python di `scripts/metrik.py`.

**v2.0.1 — 21 ID baru (JA-TL-24..JA-WR-44, taksonomi 23 → 44)** dari tiga
repo MIT: `tqkqt0/humanizer-jp` (40 pola, adaptasi Jepang dari
blader/humanizer v2.9.1), `gonta223/humanizer-ja` (20 pola + bagian
"voice"), dan `yourbright-jp/humanizer-jp` (empiris: 1.105 artikel manusia
vs 1.105 artikel Claude, topik sama; falsifikasi 7 sudut pandang: 32
terkonfirmasi / 11 melemah / 12 direklasifikasi sebagai artefak pengumpulan
/ 0 terbantah). Atribusi lengkap di `references/sources.md` bagian 4.
Yang diambil: pola/tell + daftar kata + rumus metrik + regex tell-word
(ditulis ulang sebagai pencocokan Python di `scripts/metrik.py`).
Yang TIDAK diambil: kalibrasi voice dari sampel pengguna (tqkqt0),
data korpus + crawler/infra (yourbright), instruksi install tool lain,
dan rumusan self-audit gonta223 §20 (sudah tercakup workflow verifikasi
ulang skill ini).

Aturan repo asal yang ikut diadopsi: skill ini soal NATURALNESS (Jepang
yang natural), BUKAN lolos-detektor AI dan BUKAN penilaian asal teks.
Empat janji: jangan ubah makna, jangan tambah informasi, jaga genre,
jangan over-koreksi. `speculative: true` (grade E) jangan dijelaskan
secara definitif ke user.

### F1. Grade bukti dan prioritas

| Grade | Arti |
|---|---|
| A | Bahasa Jepang langsung: paper peer-review, penelitian publik, dokumen resmi |
| B | Bahasa Jepang langsung: bulletin universitas, presentasi学会, materi ahli, tesis, dokumen proofreading resmi |
| C | Penelitian multibahasa / Eropa-sentris, diterapkan ke Jepang dengan hati-hati |
| D | textlint, GitHub, spesifikasi tool resmi (referensi implementasi) |
| E | Hipotesis praktis — belum terverifikasi langsung dalam bahasa Jepang |

| Prioritas | Bobot | Arti | Tindakan |
|---|---|---|---|
| P1 | 4 | Bukti kuat, makna aman — perbaikan permukaan | Perbaiki langsung |
| P2 | 3 | Berpengaruh pada kesan AI/terjemahan, butuh konteks | Perbaiki dengan melihat konteks |
| P3 | 1 | False positive tinggi, atau penilaian tingkat tinggi | Audit/flag ke manusia, jangan langsung ubah |

`rewrite_priority_score` = min(100, 8 × jumlah bobot semua temuan).
0 = `none`; 1–34 = `light_pass` (P1 saja); 35–69 = `standard_pass`
(P1+P2); 70–100 = `full_pass` (seluruh teks, termasuk struktur).

### F2. Daftar definitif ID taksonomi

| ID | Kategori | Prioritas | Grade | False-positive | Perbaikan cepat |
|---|---|---|---|---|---|
| JA-TL-01 | 翻訳調: pronomina/penunjuk berlebih (彼/彼女/それ/これら) | P2 | B | high | Hilangkan, atau ganti nama/istilah peran. (Di skill ini: B4 私は adalah wujud Jepangnya.) |
| JA-TL-02 | 翻訳調: subjek tak bernyawa / nomina abstrak sebagai subjek | P3 | B | high | Kalau tidak natural, ubah ke 〜から分かる / 〜を見ると / 〜は〜がある. |
| JA-TL-03 | 翻訳調: pasif + によって/により berlebih | P2 | A/B | medium | Hanya jadikan aktif kalau subjek jelas dan tanggung jawab tidak berubah. **v2.0.1 (tqkqt0 §13):** pasif berlebih menghapus agen — siapa yang melakukannya lenyap dari kalimat; kembalikan pelakunya bila ada di sumber. |
| JA-TL-04 | 翻訳調: nomina サ変 + kata kerja generik (検討を行う) | P1 | B/D | medium | Jadikan kata kerja: 検討する. (Kecuali istilah resmi: 実施 di prosedur.) |
| JA-TL-05 | 冗長: ことができる / することが可能 | P1 | D | low | Pendekkan ke できる, kecuali kemampuan/izin/aturan memang beda makna. |
| JA-TL-06 | 翻訳調: kata serapan belum定着 (アジェンダ dsb.) | P3 | A/B | high | Kata定着 dipertahankan; yang belum, ganti kata Jepang atau beri penjelasan. |
| JA-TL-07 | 係り受け: modifikasi atributif panjang (gaya relative clause) | P2 | A/B | medium | Pecah kalimat, atau jadikan penjelasan setelahnya. |
| JA-WR-08 | 係り受け: rantai の / partikel berulang | P1 | A/D | medium | Ubah ke kata kerja, gabung nomina, atau pecah kalimat. |
| JA-WR-09 | 係り受け: kalimat >100 karakter, koma ≥4, subjek-predikat jauh | P1 | A | medium | Pecah di batas makna; dekatkan subjek-predikat. |
| JA-WR-10 | 係り受け: koma mekanis / tidak membantu | P2 | A | high | Jangan hitung jumlah koma saja — nilai dari ambiguitas makna dan jarak係り受け. |
| JA-AI-11 | Struktur-AI: konektor formulaik berulang (まず/さらに/一方で/このように) | P2 | A/D/E | high | Sisakan 1–2, sisanya lebur ke alur kalimat; jangan tambah hubungan yang tidak ada di sumber. **v2.0.1 (yourbright):** つまり ditambahkan — 一方/つまり di awal kalimat dihitung di detail temuan (bukan temuan terpisah, supaya tidak ganda dengan hitungan konektor). |
| JA-AI-12 | Struktur-AI: kata abstrak/total (重要/効果的/不可欠 dsb.) | P3 | B/E | high | Hapus penekan, majukan objek/kondisi/alasan yang memang ada di teks. **v2.0.1 (tqkqt0 §2/§38, gonta223 No. 2):** + kata ketenaran/media (各種メディアで取り上げられ, 大手メディアが報道, 著名な専門家による, SNSでも大きな話題に, フォロワー数) + kata evaluasi tetap (浮き彫りにして, 多面的な, 画期的な, 注目に値する, 重要な示唆を与え, 〜が求められ, 高い水準, 誇る, 豊かな, 心に響く, 圧巻の, ではないでしょうか). 「高い水準で実現されている」 tidak ditulis terpisah — tercakup 「高い水準」. |
| JA-AI-13 | Struktur-AI: bullet/heading terlalu rapi dan seragam | P2 | B/E | high | Sesuaikan urutan tindakan/argumen; bullet yang memang perlu dipertahankan. **v2.0.1 (tqkqt0 §15):** + bold overuse (tebal di mana-mana). **Caveat yourbright:** dekorasi (bullet/heading/bold) adalah artefak pengumpulan, BUKAN sidik jari linguistik — perseptual, bukan linguistik; jangan hitung sendirian (prinsip pack, §E2). |
| JA-AI-14 | Struktur-AI: penutup template (このように〜重要です / 今後も注目されます) | P2 | B/E | high | Tutup hanya dengan penilaian/kondisi/batas yang ada di sumber; jangan cuma ganti akhiran. **v2.0.1 (tqkqt0 §6/§25, gonta223 No. 2):** + template 「課題と今後の展望」 + kesimpulan positif kosong (〜といえます, 〜と言えるでしょう, 今後の展開が注目されます). |
| JA-AI-15 | Struktur-AI: kurang konkret, ditutup generalisasi | P3 | B/E | high | Majukan orang/waktu/objek/langkah yang memang ada; jangan tambah fakta baru. |
| JA-MT-16 | post-editese: simplification (makna menipis karena dipendekkan) | P3 | C | high | Audit saja; kembalikan nuansa yang perlu, jangan pendekkan demi pendek. |
| JA-MT-17 | post-editese: normalisation (terlalu standar, kehilangan warna) | P3 | C | high | Audit saja; kembalikan gaya khas genre/jarak penutur. |
| JA-MT-18 | post-editese: interference (urutan kata/subjek/kala bahasa sumber tertinggal) | P2 | B/C | medium | Lepas dari korespondensi sumber; susun ulang dengan fokus/elispsi/word order Jepang. |
| JA-MT-22 | post-editese: fakta/modalitas bergeser (kemungkinan → kepastian) | P2 | A/B | high | Jaga derajat kepastian, negasi, kondisi, dan cakupan; lipat hanya lindung nilai yang ganda. |
| JA-SP-23 | Terjemahan ahli: istilah/tulisan tidak konsisten | P2 | A/B | medium | Ikuti glosarium/terjemahan yang ada/kebiasaan bidang; jangan ganti demi penampilan. |
| JA-RB-19 | Redundansi mekanis: 〜において/〜に関して, ganda negatif | P1 | B/D | medium | Ringkaskan kandidatnya; jangan paksa di gaya hukum/ilmiah. **v2.0.1 (tqkqt0 §23):** + この目標を達成するために→達成するには, 現時点においては→今は. 「処理を行うことが可能です」 TIDAK ditambahkan — sudah tercakup JA-TL-05 (ことができる); menambahnya akan menghitung ganda. |
| JA-LLM-20 | Tingkat tinggi: fokus paragraf, konsistensi suara, jarak ke pembaca | P3 | C/E | high | Audit dengan alasan + ID kategori; dilarang tambah fakta. |
| JA-WR-21 | Campur gaya: 敬体/常体/である tercampur tak beraturan | P1 | B/D | medium | Satukan ke satu gaya sesuai keperluan; kecuali kutipan/tabel/label. |

### F2b. ID baru v2.0.1 (21 ID: JA-TL-24..JA-WR-44)

Penomoran melanjutkan urutan geonwoo (24+). Grade E = hipotesis praktis
dari repo sumber (belum terverifikasi langsung dalam bahasa Jepang) —
kecuali JA-AI-39 yang berakar di temuan empiris yourbright (grade B).

| ID | Kategori | Prioritas | Grade | False-positive | Perbaikan cepat |
|---|---|---|---|---|---|
| JA-TL-24 | 翻訳調: sumber samar (専門家によれば/〜と言われています/調査結果が示すように/多くの企業が/業界関係者によると) | P2 | E | medium | Minta sumbernya; kalau memang tidak ada di teks, hapus klaimnya. |
| JA-AI-25 | Struktur-AI: fakta + pelengkap signifikansi (〜を示しており/〜を物語っています/〜を浮き彫りにしており) | P2 | E | medium | Buang pelengkap signifikansi; biarkan faktanya bicara. |
| JA-TL-26 | 翻訳調: penghindaran kopula (となっています/という役割を果たしています/を有しています/が挙げられます/が可能となっています) | P2 | E | medium | Pakai だ/である atau kata kerja langsung. |
| JA-AI-27 | Struktur-AI: paralelisme negatif berulang (〜ではない。〜だ。/ 〜だけでなく) | P2 | E | high | Variasikan struktur; satu kontras cukup. |
| JA-WR-28 | Parafrase berlebih: acuan yang sama diputar lewat sinonim supaya tidak berulang | P3 | E | high | Audit manusia — biarkan pengulangan yang wajar; jangan paksa variasi. |
| JA-AI-29 | Rentang tanpa makna: 〜から〜まで untuk dua hal yang skalanya berbeda | P3 | E | high | Audit manusia — bandingkan hanya yang sebanding. |
| JA-AI-30 | Struktur-AI: frasa chat di prosa (お役に立てば幸いです/もちろんです/承知しました/おっしゃる通りです/〜しましょうか/以下に示します/ぜひお試しください) | P1 | E | low | Hapus; esai bukan percakapan. |
| JA-AI-31 | Struktur-AI: alasan batas pengetahuan (私の知識の範囲では/詳細は明らかにされていません/表舞台には出ていない/〜と推測されます sebagai pengganti fakta) | P2 | E | medium | Cari sumbernya, atau akui dengan kalimat sendiri. Bagian gap-filling (menambal kekosongan dengan dugaan) hanya dinilai manusia. |
| JA-AI-32 | Struktur-AI: nada menjilat (素晴らしいご質問ですね/おっしゃる通り/非常に良い指摘です) | P2 | E | low | Hapus pujian; langsung jawab. おっしゃる通りです ditangkap JA-AI-30 (P1) — entri ini hanya bentuk telanjang, supaya tidak ganda. |
| JA-TL-33 | 翻訳調: 中黒によるカタカナ複合語 (データ・ドリブン/リアル・タイム) | P1 | E | medium | Tulis dengan kata Jepang atau katakana tanpa 中黒. Guard: lewati bila diikuti ： atau : (label pembicara naskah, mis. ハガネ・テツ：). Batasan sisa: daftar paralel katakana (リンゴ・ミカン) dan pemisah nama katakana di prosa (ジョン・スミスは…) ikut terdeteksi — cek konteks. |
| JA-AI-34 | Struktur-AI: ungkapan pseudo-mendalam (本質的には/突き詰めると/要するに/真に問われているのは/根本的な問題は/そもそも論として) + tell-word 整理する/しておきたい | P2 | E | medium | Ganti dengan kalimat konkret. 整理する/しておきたい dipetakan ke ID ini (frasa wacana formulaik yang terdengar rapi tanpa menambah isi). |
| JA-AI-35 | Struktur-AI: pembuka template / narasi pendahuluan (本記事では〜について解説します/まずは〜から見ていきましょう/順に整理していきます/近年、〜が急速に進展しており/〜が注目を集めています) | P2 | E | low | Mulai dari isi, bukan dari pengumuman isi. |
| JA-AI-36 | Pernyataan ulang tepat setelah heading (heading diparafrase sebagai baris pertama) | P3 | E | high | Audit manusia — hapus pengulangan, langsung ke isi. |
| JA-AI-37 | Tumpukan punchline + aforisme: kalimat pendek aforistik beruntun (X は Y の Z である / X は罠になる / X は道具ではなく鏡だ) | P3 | E | high | Audit manusia — variasikan ritme; satu aforisme cukup. |
| JA-AI-38 | Struktur-AI: pembuka percakapan (正直に言うと/ぶっちゃけ/実のところ/ここだけの話/率直に言えば sebagai jeda teatrikal sebelum klaim biasa) | P2 | E | low | Hapus; nada esai tetap formal. |
| JA-AI-39 | 体言止め berlebih: 3+ kalimat berakhir nomina berturut-turut | P2 | B | medium | Pecah ritme. 1–2 per paragraf DIIZINKAN, bahkan dianjurkan yourbright (lihat §E1) — hanya run ≥3 yang ditandai, satu temuan per run. Kalimat dianggap taigen-dome bila karakter terakhirnya kanji/katakana; akhiran nomina hiragana terlewat (batasan). |
| JA-AI-40 | Struktur-AI: pembuka menggurui (ここで重要なのは〜/〜について理解しておく必要があります/注意すべき点として) | P2 | E | medium | Hapus pembuka; langsung ke isi. |
| JA-TL-41 | Penghindaran berlebih (hedge bertumpuk sampai tidak ada yang dikatakan: 場合によっては一定の効果をもたらす可能性があるとも考えられます) | P3 | E | high | Audit manusia — pilih satu derajat kepastian dan nyatakan. |
| JA-AI-42 | Teks "diff-talk": menjelaskan apa yang BERUBAH, bukan apa bendanya (dokumen/komentar) | P3 | E | high | Audit manusia, prioritas terendah — hanya relevan untuk dokumen/komentar, bukan esai. |
| JA-AI-43 | Emoji di prosa/heading/bullet | P2 | E | low | Hapus. ♪/♫ (U+266A/U+266B) DIKECUALIKAN — itu penanda nyanyian/bunyi di naskah (stage direction), bukan emoji. |
| JA-WR-44 | Tanda baca tidak konsisten: curly quotes campur 「」, kurung half-width + full-width berdampingan, spasi tidak rata setelah ! / ? | P2 | E | high | Samakan. **Hanya dihitung bila ada tell lain** — sendirian bukan bukti (lingkungan input/CMS; tqkqt0 sendiri memperingatkan ini). Di kamishibai: () half-width + （） full-width berdampingan adalah artefak ekstraksi, bukan kesalahan penulis. |

### F3. Pemetaan ke bagian A–E (jangan duplikasi)

- Sudah tercakup di atas (ID hanya jadi label tambahannya): B2 → JA-WR-09;
  B3 → JA-TL-05 + JA-RB-19; B4 → JA-TL-01; B5 → JA-AI-11; B6 → JA-AI-13;
  C1 → JA-TL-01/02/03/07 + JA-MT-18; C2 → JA-TL-04; C3 → JA-MT-18 +
  JA-TL-01; D1 → JA-AI-12 (berdekatan, tidak identik); D2 → JA-TL-06;
  D3 → JA-WR-21; A3 → JA-WR-21 (sebagian).
- Baru dari adopsi ini (belum ada di A–E): JA-TL-02 sebagai butir sendiri,
  JA-TL-07, JA-WR-08, JA-WR-10, JA-AI-14, JA-AI-15, JA-MT-16, JA-MT-17,
  JA-MT-18, JA-MT-22, JA-SP-23, JA-RB-19, JA-LLM-20, JA-WR-21 sebagai
  butir sendiri.
- Tetap milik skill ini saja (tanpa ID geonwoo): A1, A2 (temuan LEVEL),
  D4, D5.
- **v2.0.1 — pemetaan ID baru:** JA-TL-24 → C1 (sumber); JA-AI-25 →
  D1 (penekan signifikansi); JA-TL-26 → C2 (kata kerja kosong);
  JA-AI-27 → B5 (paralelisme); JA-WR-28 → D5 (pengulangan, dibalik);
  JA-AI-29 → C1 (bandingan); JA-AI-30/32/38/40 → A3 (nada);
  JA-AI-31 → D5 (kekosongan); JA-TL-33 → D2 (katakana); JA-AI-34 →
  D1 (penekan); JA-AI-35 → B5 (pembuka); JA-AI-36 → B6 (pengulangan
  struktural); JA-AI-37 → B2 (ritme); JA-AI-39 → B2 (ritme, taigen-dome);
  JA-TL-41 → D1 (hedge); JA-AI-42 → D5 (isi kosong); JA-AI-43 →
  D (dekorasi); JA-WR-44 → D (tanda baca). §E1/E2 adalah rumah bagi
  anti-tell dan guardrail yang tidak punya ID.

### F4. Yang dideteksi otomatis vs yang butuh penilaian manusia

`scripts/metrik.py` mendeteksi otomatis (pencocokan permukaan, tanpa
analisis morfologi): JA-TL-03, JA-TL-04, JA-TL-05, JA-TL-06, JA-WR-08,
JA-WR-09, JA-WR-21, JA-AI-11, JA-AI-12, JA-AI-14, JA-RB-19
**+ v2.0.1: JA-TL-24, JA-AI-25, JA-TL-26, JA-AI-27, JA-AI-30, JA-AI-31
(bagian daftar kata), JA-AI-32, JA-TL-33, JA-AI-34, JA-AI-35, JA-AI-38,
JA-AI-39, JA-AI-40, JA-AI-43, JA-WR-44.** Sisanya
(JA-TL-01, JA-TL-02, JA-TL-07, JA-WR-10, JA-AI-13, JA-AI-15, JA-MT-16,
JA-MT-17, JA-MT-18, JA-MT-22, JA-SP-23, JA-LLM-20
**+ v2.0.1: JA-WR-28, JA-AI-29, JA-AI-31 (bagian gap-filling), JA-AI-36,
JA-AI-37, JA-TL-41, JA-AI-42**) HANYA dinilai manusia dengan tabel di
atas — skrip tidak mencoba menebaknya. Keterbatasan skrip:
tidak ada protected-span masking (kutipan 「...」 ikut dipindai) — P2/P3
wajib dicek konteksnya sebelum diubah.

### F5. Metrik ritme + tell-word (v2.0.1, yourbright)

Benchmark dari yourbright (1.105 artikel manusia vs 1.105 artikel Claude,
topik sama). Keempat metrik DILAPORKAN di `metrik.py` (bagian "metrik
ritme"), di Rust CLI (`jlpt-check`), dan di MCP `analyze` (kunci
`metrics`) — ketiganya cermin, angka yang sama pada teks yang sama.

| Metrik | Manusia (median) | AI (median) | Bagus | Keterangan |
|---|---|---|---|---|
| sent_len_cv | 0,81 | 0,55 | ≥ 0,70 | pstdev(panjang kalimat) / rata-rata, kalimat ≥ 2 karakter, blok kode + marka markdown dibuang dulu. **Satu-satunya metrik yang jadi temuan: CV < 0,70 pada ≥ 10 kalimat → 1 temuan [P1 JA-CV] (bobot 4).** |
| period_per_1k | 12,0 | 19,5 | ≤ 14 | Jumlah 。 per 1.000 karakter non-spasi. Hanya diagnostik — teks pembelajar N4 berkaliamat pendek, jadi densitas periodanya tinggi BY DESIGN, bukan tell. |
| comma_per_sent | 0,0 | 1,0 | campuran (termasuk kalimat tanpa koma) | Jumlah 、 per kalimat. Hanya diagnostik — "flag bila setiap kalimat punya ≥ 1 koma" di laporan sumber berarti dilaporkan sebagai diagnostik, bukan temuan berbobot (paragraf Skoring laporan: hanya CV yang jadi temuan). |
| hiragana_ratio | 0,30 | 0,48 | ≤ 0,42 | Karakter hiragana / karakter non-spasi. Hanya diagnostik — teks N4 dibatasi kanji N5+N4, jadi hiragananya berat BY DESIGN, bukan tell. Melengkapi rasio kanji yang sudah ada. |

**Mengapa ambang CV ≥ 10 kalimat:** di bawah 10 kalimat CV tidak stabil
secara statistik (satu kalimat menggesernya > 0,1) dan teks pembelajar N4
yang bersih memang pendek-seragam — tanpa ambang, teks uji-n4 yang bersih
(CV 0,39, 6 kalimat) akan kena temuan P1 dan merusak invarian "teks bersih
= 0 temuan". Di bawah 3 kalimat CV dilaporkan 0,00 (skrip acuan yourbright
menolak < 3 kalimat). **JA-CV bukan ID pola** — labelnya `[P1 JA-CV]`,
tercatat di taksonomi sebagai temuan metrik, bukan salah satu dari 44 ID.

**Pemetaan tell-word (yourbright):**

| Tell-word / pola | Pemetaan | Keterangan |
|---|---|---|
| 整理する/しておきたい | JA-AI-34 | Frasa wacana formulaik; dihitung sebagai temuan JA-AI-34. |
| 地味 / けれど | flag-only | Dilaporkan di output, TIDAK dihitung, skor tidak berubah, jangan auto-rewrite — butuh konteks. |
| 一方/つまり di awal kalimat | JA-AI-11 | Dilipat ke string detail JA-AI-11 (bukan temuan terpisah — menghindari hitung ganda dengan cek konektor agregat). |
| (本記事\|この記事)で(は\|も) | JA-AI-35 | Sudah tercakup regex JA-AI-35. |
| といえます | JA-AI-14 | Ditambahkan ke regex JA-AI-14. |
| 高い水準 / ではないでしょうか | JA-AI-12 | Ditambahkan ke daftar JA-AI-12. |

**Disiplin falsifikasi (yourbright):** setiap tell diukur ulang dari 7
sudut pandang — 32 terkonfirmasi, 11 melemah, 12 direklasifikasi sebagai
artefak pengumpulan, 0 terbantah. Pelajaran untuk skill ini: klaim tell
harus tahan uji ulang; yang ternyata artefak (mis. dekorasi) dicatat
sebagai caveat, bukan dihapus diam-diam (lihat JA-AI-13, §E2).
