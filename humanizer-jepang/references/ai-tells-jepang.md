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

## F. Taksonomi naturalness (adopsi geonwoo-japanese-humanizer)

Bagian ini adalah **satu-satunya definisi ID taksonomi** di skill ini.
ID-ID di bawah dipakai persis sama di: flowchart ringkas `SKILL.md`,
penjelasan temuan `scripts/metrik.py` (bagian naturalness), dan (nanti)
flowchart penuh `docs/flowchart.md`. Jangan buat ID lain — pakai yang di
sini. Temuan LEVEL (pola di atas target dari `metrik.py`) bukan taksonomi:
kategorinya adalah `LEVEL` + level polanya (mis. `LEVEL-N3` untuk pola N3
di teks N4).

Diadopsi dari repo `geonwoo-jeong/japanese-humanizer` (MIT; salinan mentah
di `~/workspace/jlpt-scrape-full/geonwoo-japanese-humanizer/`, atribusi
lengkap di `references/sources.md` bagian 4). Yang diambil: taksonomi
(`taxonomy.md`), resep cepat (`quick-rules.md`), sistem prioritas P1/P2/P3
+ `rewrite_priority_score`, dan daftar bukti (`evidence.md`). Yang TIDAK
diambil: kemasan plugin Claude Code/Codex/Cursor/skills.sh (distribusi
mereka) dan skrip Node-nya — skrip itu hanya DIBACA, idenya ditulis ulang
sebagai pencocokan Python di `scripts/metrik.py`.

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
| JA-TL-03 | 翻訳調: pasif + によって/により berlebih | P2 | A/B | medium | Hanya jadikan aktif kalau subjek jelas dan tanggung jawab tidak berubah. |
| JA-TL-04 | 翻訳調: nomina サ変 + kata kerja generik (検討を行う) | P1 | B/D | medium | Jadikan kata kerja: 検討する. (Kecuali istilah resmi: 実施 di prosedur.) |
| JA-TL-05 | 冗長: ことができる / することが可能 | P1 | D | low | Pendekkan ke できる, kecuali kemampuan/izin/aturan memang beda makna. |
| JA-TL-06 | 翻訳調: kata serapan belum定着 (アジェンダ dsb.) | P3 | A/B | high | Kata定着 dipertahankan; yang belum, ganti kata Jepang atau beri penjelasan. |
| JA-TL-07 | 係り受け: modifikasi atributif panjang (gaya relative clause) | P2 | A/B | medium | Pecah kalimat, atau jadikan penjelasan setelahnya. |
| JA-WR-08 | 係り受け: rantai の / partikel berulang | P1 | A/D | medium | Ubah ke kata kerja, gabung nomina, atau pecah kalimat. |
| JA-WR-09 | 係り受け: kalimat >100 karakter, koma ≥4, subjek-predikat jauh | P1 | A | medium | Pecah di batas makna; dekatkan subjek-predikat. |
| JA-WR-10 | 係り受け: koma mekanis / tidak membantu | P2 | A | high | Jangan hitung jumlah koma saja — nilai dari ambiguitas makna dan jarak係り受け. |
| JA-AI-11 | Struktur-AI: konektor formulaik berulang (まず/さらに/一方で/このように) | P2 | A/D/E | high | Sisakan 1–2, sisanya lebur ke alur kalimat; jangan tambah hubungan yang tidak ada di sumber. |
| JA-AI-12 | Struktur-AI: kata abstrak/total (重要/効果的/不可欠 dsb.) | P3 | B/E | high | Hapus penekan, majukan objek/kondisi/alasan yang memang ada di teks. |
| JA-AI-13 | Struktur-AI: bullet/heading terlalu rapi dan seragam | P2 | B/E | high | Sesuaikan urutan tindakan/argumen; bullet yang memang perlu dipertahankan. |
| JA-AI-14 | Struktur-AI: penutup template (このように〜重要です / 今後も注目されます) | P2 | B/E | high | Tutup hanya dengan penilaian/kondisi/batas yang ada di sumber; jangan cuma ganti akhiran. |
| JA-AI-15 | Struktur-AI: kurang konkret, ditutup generalisasi | P3 | B/E | high | Majukan orang/waktu/objek/langkah yang memang ada; jangan tambah fakta baru. |
| JA-MT-16 | post-editese: simplification (makna menipis karena dipendekkan) | P3 | C | high | Audit saja; kembalikan nuansa yang perlu, jangan pendekkan demi pendek. |
| JA-MT-17 | post-editese: normalisation (terlalu standar, kehilangan warna) | P3 | C | high | Audit saja; kembalikan gaya khas genre/jarak penutur. |
| JA-MT-18 | post-editese: interference (urutan kata/subjek/kala bahasa sumber tertinggal) | P2 | B/C | medium | Lepas dari korespondensi sumber; susun ulang dengan fokus/elispsi/word order Jepang. |
| JA-MT-22 | post-editese: fakta/modalitas bergeser (kemungkinan → kepastian) | P2 | A/B | high | Jaga derajat kepastian, negasi, kondisi, dan cakupan; lipat hanya lindung nilai yang ganda. |
| JA-SP-23 | Terjemahan ahli: istilah/tulisan tidak konsisten | P2 | A/B | medium | Ikuti glosarium/terjemahan yang ada/kebiasaan bidang; jangan ganti demi penampilan. |
| JA-RB-19 | Redundansi mekanis: 〜において/〜に関して, ganda negatif | P1 | B/D | medium | Ringkaskan kandidatnya; jangan paksa di gaya hukum/ilmiah. |
| JA-LLM-20 | Tingkat tinggi: fokus paragraf, konsistensi suara, jarak ke pembaca | P3 | C/E | high | Audit dengan alasan + ID kategori; dilarang tambah fakta. |
| JA-WR-21 | Campur gaya: 敬体/常体/である tercampur tak beraturan | P1 | B/D | medium | Satukan ke satu gaya sesuai keperluan; kecuali kutipan/tabel/label. |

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

### F4. Yang dideteksi otomatis vs yang butuh penilaian manusia

`scripts/metrik.py` mendeteksi otomatis (pencocokan permukaan, tanpa
analisis morfologi): JA-TL-03, JA-TL-04, JA-TL-05, JA-TL-06, JA-WR-08,
JA-WR-09, JA-WR-21, JA-AI-11, JA-AI-12, JA-AI-14, JA-RB-19. Sisanya
(JA-TL-01, JA-TL-02, JA-TL-07, JA-WR-10, JA-AI-13, JA-AI-15, JA-MT-16,
JA-MT-17, JA-MT-18, JA-MT-22, JA-SP-23, JA-LLM-20) HANYA dinilai manusia
dengan tabel di atas — skrip tidak mencoba menebaknya. Keterbatasan skrip:
tidak ada protected-span masking (kutipan 「...」 ikut dipindai) — P2/P3
wajib dicek konteksnya sebelum diubah.
