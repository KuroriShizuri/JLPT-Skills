# Sumber — Daftar Asal-Usul Data (Sitasi Saja)

Berkas ini adalah **satu-satunya** berkas di skill `humanizer-jepang`
yang boleh memuat URL — dan URL di sini adalah **sitasi asal-usul
data, bukan langkah kerja**. Tidak ada satu pun URL di bawah ini yang
boleh dipakai sebagai langkah ("buka situs ini", "pakai demo web ini").
Semua pengecekan dilakukan dengan alat dan data yang dibundel; lihat
`SKILL.md`.

## 1. Kosakata yang dibundel (di skill jlpt)

### elzup/jlpt-word-list
- Repo: https://github.com/elzup/jlpt-word-list
- Lisensi: MIT. Bintang: 102.
- Isi: daftar kata JLPT N1–N5 (per level, `src/n5.csv` … `src/n1.csv`,
  kolom `expression,reading,meaning,tags`). Data asli dari deck Anki
  chyyran/jlpt-anki-decks, berbasis tanos.co.uk.
- Yang dibundel di paket ini: `../jlpt/data/vocab-n5-min.csv` (718
  kata) dan `../jlpt/data/vocab-n4-min.csv` (668 kata). Diambil
  28 November 2026, apa adanya, tanpa diubah isinya.

### Bluskyo/JLPT_Vocabulary — sumber data acuan
- Repo: https://github.com/Bluskyo/JLPT_Vocabulary
- Data: tanos.co.uk (https://www.tanos.co.uk/jlpt/), lisensi CC-BY
  oleh Jonathan Waller. Lisensi repo: MIT. Bintang: ~30.
- Peran: sumber data acuan kosakata dan kanji N1–N5 saat skill ini
  dibangun. Tidak dibundel sebagai file (datanya setara dengan elzup,
  yang sudah dibundel).

### Halaman topik jlpt-n5 — direktori penemuan
- URL: https://github.com/topics/jlpt-n5
- Isi (saat dibaca 28 November 2026): 46 repositori publik dengan tag
  jlpt-n5 — dataset JSON kanji/kosakata terstruktur per level, materi
  N5–N1 gratis, 802 kata N5 + tautan jisho.org untuk 233 kanji, kamus
  frekuensi JIDict N1–N5 Jepang–Indonesia, aplikasi JLPT Path (N5 &
  N4), situs belajar berbasis Minna no Nihongo.
- Peran: dipakai saat riset untuk menemukan sumber-sumber di atas.
  Bukan langkah kerja.

## 2. Tata bahasa — asal-usul daftar pola

### hanabira.org
- URL: https://hanabira.org/japanese/grammar-downloads
- Repo: https://github.com/tristcoil/hanabira.org (MIT)
- Isi: 828 pola tata bahasa (N5 136, N4 124, N3 132, N2 191, N1 245),
  PDF per level dan CSV, gratis.
- Peran: sumber utama daftar pola di `references/jlpt-n4-grammar.md`
  dan `references/jlpt-n3plus-flags.md`. Daftarnya sudah disalin ke
  dalam skill — yang dipakai skill adalah salinan itu, bukan situsnya.

### jpnotes.dev (Ralphbupt/japanese-grammar)
- Repo: https://github.com/Ralphbupt/japanese-grammar
- Situs: https://jpnotes.dev
- Isi: catatan tata bahasa JLPT gratis N5–N1 — 93 pelajaran, 553
  poin (N5 = pelajaran 0–17, N4 = 18–34, N3 = 35–58, N2 = 59–75,
  N1 = 76–92), 4000+ soal latihan, deck Anki per level. Konten
  CC BY-NC 4.0; kode MIT. Bintang: 13.
- Peran: nomor pelajaran jpnotes adalah sumber pendukung (level
  pelajaran, bukan per pola); penentu kalau dua sumber berbeda
  pendapat soal level sebuah pola adalah Bunpro — sebagai fakta
  pemetaan, bukan sebagai langkah membuka situs.

### edewakaru dan elon.io (dasar putusan 〜べし = N1)
- **edewakaru** — halaman "〜べし｜JLPT N1" menaruh 〜べし di N1.
- **elon.io** — menaruh 〜べし di level N1.
- Peran: dua sumber independen ini adalah dasar putusan bundle N1
  untuk 〜べし (lihat `jlpt/data/level-per-source.csv`). Bunpro
  diduga N1 tetapi belum terverifikasi langsung (Bunpro memblokir
  crawler), jadi kolom Bunpro untuk 〜べし berisi `?`.

## 3. Naturalness — adopsi geonwoo-japanese-humanizer (v2.0.0) + tiga repo humanizer (v2.0.1)

### geonwoo-jeong/japanese-humanizer
- Repo: https://github.com/geonwoo-jeong/japanese-humanizer
- Lisensi: MIT. Bintang: 5. Dibuat: 2026-07-01.
- Isi: Agent Skill yang mengubah teks AI/terjemahan menjadi bahasa
  Jepang natural dengan makna tetap. BUKAN alat lolos-detektor (README
  tegas: bukan untuk melewati detektor AI, tidak menilai asal teks).
  Empat janji: jangan ubah makna, jangan tambah, jaga genre, jangan
  over-koreksi.
- Yang diambil (diambil 28 November 2026, tanpa git clone — curl file
  mentah dari `raw.githubusercontent.com`, branch `main`, path
  `plugins/japanese-humanizer/skills/japanese-humanizer/`): `SKILL.md`,
  `references/taxonomy.md`, `references/quick-rules.md`,
  `references/revision-playbook.md`, `references/evidence.md`,
  `scripts/profile-japanese-text.mjs` (yang terakhir ini REFERENSI BACA
  SAJA — tidak dieksekusi, tidak diinstal).
- Salinan mentah (jejak): `~/workspace/jlpt-scrape-full/
  geonwoo-japanese-humanizer/` (termasuk `README.md` dan `LICENSE`).
- Yang diadopsi ke skill ini: taksonomi AI-tells (kategori + ID + grade
  bukti + risiko false-positive + prioritas P1/P2/P3) → 
  `references/ai-tells-jepang.md` bagian F; resep cepat per pola →
  kolom "Perbaikan cepat" di tabel yang sama; sistem prioritas P1/P2/P3
  + `rewrite_priority_score` → urutan perbaikan di `SKILL.md` dan
  `scripts/metrik.py` (bagian naturalness); daftar bukti di bawah →
  bagian ini.
- Yang TIDAK diambil: kemasan plugin Claude Code/Codex/Cursor/skills.sh
  (distribusi mereka) — diambil ISINYA, bukan kemasannya. Tidak ada
  instalasi, tidak ada redirect (semua langkah tetap pakai alat/data
  bundel; tidak ada URL repo ini di `SKILL.md` — atribusi cukup di sini).

### tqkqt0/humanizer-jp (v2.0.1 — 21 ID baru)
- Repo: https://github.com/tqkqt0/humanizer-jp
- Lisensi: MIT. Isi: 40 pola (bagian 1–33 selaras upstream + 34–40
  khusus Jepang), adaptasi bahasa Jepang dari blader/humanizer v2.9.1
  (MIT, Copyright (c) 2025 Siqi Chen), berdasarkan Wikipedia Signs of
  AI writing (WikiProject AI Cleanup).
- Yang diambil: daftar pola + kata peringatan (tanda AI) → 21 ID baru
  (bersama gonta223 + yourbright) dan 6 perluasan ID lama di
  `references/ai-tells-jepang.md` bagian F; prinsip pack + guardrail
  false-positive → bagian E2; daftar kata tell-word → `scripts/metrik.py`.
- Yang TIDAK diambil: kalibrasi voice dari sampel pengguna (sampel
  menimpa aturan) — bundle ini tidak punya mekanisme sampel pengguna;
  dicatat sebagai ide masa depan, tidak diimplementasikan.

### gonta223/humanizer-ja (v2.0.1 — 21 ID baru)
- Repo: https://github.com/gonta223/humanizer-ja
- Lisensi: MIT, Copyright (c) 2026 SuguruKun_ai. Isi: 20 pola dalam
  5 kategori + bagian "voice" (1 pengalaman, 1 opini, pecah ritme,
  akui ketidaklengkapan).
- Yang diambil: daftar pola → 21 ID baru (bersama tqkqt0 + yourbright)
  dan perluasan JA-AI-12/JA-AI-14; aturan voice → panduan rewrite di
  `SKILL.md` Langkah 4.
- Yang TIDAK diambil: rumusan self-audit §20 — sudah tercakup workflow
  verifikasi ulang skill ini; duplikasi dihindari.

### yourbright-jp/humanizer-jp (v2.0.1 — 4 metrik ritme + tell-word)
- Repo: https://github.com/yourbright-jp/humanizer-jp
- Lisensi: MIT untuk kode. Isi: riset empiris — 1.105 artikel manusia
  vs 1.105 artikel Claude, topik sama; pengukuran ulang falsifikasi
  dari 7 sudut pandang: 32 terkonfirmasi / 11 melemah / 12
  direklasifikasi sebagai artefak pengumpulan / 0 terbantah.
- Yang diambil: 4 metrik ritme (sent_len_cv, period_per_1k,
  comma_per_sent, hiragana_ratio) + benchmark manusia/AI-nya → 
  `scripts/metrik.py` (bagian "metrik ritme"), Rust CLI, MCP `analyze`,
  dan `references/ai-tells-jepang.md` bagian F5; regex tell-word →
  pemetaan di bagian F5; anti-tell (tanda manusia yang dipertahankan) →
  bagian E1; urutan prioritas (ritme dulu, lalu tanda baca, lalu
  tell-word, lalu struktur) → `SKILL.md` Langkah 4 butir 8.
- Yang TIDAK diambil: data korpus itu sendiri (ekspor D1 / teks artikel)
  dan infra crawler / Cloudflare Worker — di luar cakupan (butuh akun +
  jaringan; bundle ini offline saja).
- Catatan: ketiga repo di atas adalah sumber POLA/TEMUAN saja; tidak ada
  kode yang disalin kecuali rumus metrik (CV, densitas, rasio) dan regex
  tell-word, yang ditulis ulang di `metrik.py` kami.

### Bukti akademik humanizer (dari evidence.md repo di atas)

Daftar ini adalah isi tabel "主要資料" di `evidence.md` — 28 butir
(brief awal menyebut 31; hitungan aktual dari berkasnya adalah 28).
Dipakai sebagai sinyal audit untuk urutan perbaikan, bukan sebagai
penilaian asal teks.

- Zaitsu & Jin 2023, PLOS ONE — fungsi kata, partikel bigram, posisi
  koma dalam gaya Jepang:
  https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0288453
- Zaitsu et al. 2024, PLOS ONE — pola frasa komentar publik Jepang:
  https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0299031
- PLOS ONE 2025, multi-LLM stylometry — gaya Jepang beberapa LLM:
  https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0335369
- Frontiers 2026, Japanese LLM fingerprint:
  https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1771115/full
- Y. F. Meldrum, Translationese-Specific Linguistic Characteristics —
  pronomina orang ketiga, paragraf panjang, gaya terjemahan.
- 阿辺川武ほか「英日翻訳における受動態の訳し方の分析」— pasif
  Inggris-Jepang dinilai dari gaya dan hubungan subjek, bukan
  dipertahankan begitu saja.
- 文化庁「公用文作成の考え方」— 係り受け, ganda negatif, kata
  serapan, pertimbangan pembaca.
- JSA「JIS原案作成のための手引」— kalimat aktif, pecah kalimat
  panjang, ringkasan ungkapan aturan yang redundan:
  https://webdesk.jsa.or.jp/pdf/dev/md_1249.pdf
- 国立国語研究所「外来語」言い換え提案, penjelasan tentang koma —
  kata serapan belum定着, koma dan jarak係り受け.
- 国立国語研究所「病院の言葉」— istilah ahli tidak dihapus, beri
  penjelasan sesuai pembaca:
  https://www2.ninjal.ac.jp/byoin/
- Toral 2019, Post-editese — simplification, normalisation,
  interference pada teks pasca-edit mesin:
  https://aclanthology.org/W19-6627/
- AAMT「機械翻訳ポストエディットガイドライン」— pemeriksaan manusia
  pasca-MT (termasuk AI generatif), cakupan light/full, istilah:
  https://aamt.info/wp-content/uploads/2025/07/AAMT_PE_Guideline_Ver1.0.pdf
- 大西夢「AI生成文からみた『自然な日本語』についての研究」(Hiroshima-U)
  — panjang kalimat, konektor, akhir kalimat, keseragaman paragraf
  sebagai sinyal audit naturalness:
  https://home.hiroshima-u.ac.jp/jshira/papers/AI%E7%94%9F%E6%88%90%E6%96%87%E3%81%8B%E3%82%89%E3%81%BF%E3%81%9F%E3%80%8C%E8%87%AA%E7%84%B6%E3%81%AA%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%80%8D%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%E3%81%AE%E7%A0%94%E7%A9%B6%EF%BC%88%E5%A4%A7%E8%A5%BF%E5%A4%A2%EF%BC%89.pdf
- 田野村忠温「日本語コーパスとコロケーション」— kealamian gabungan
  kata (kolokasi):
  https://www.jstage.jst.go.jp/article/gengo/138/0/138_1/_pdf
- 劉明綱「コーパスに見る中日翻訳における『明示化』の特徴」—
  eksplisitasi dalam terjemahan:
  https://jaits.jpn.org/home/kaishi2010/pdf/08_Liu_MingKang.pdf
- 島田紗裕華ほか「機械翻訳向けプリエディットのための情報明示化方略の体系化」:
  https://www.anlp.jp/proceedings/annual_meeting/2022/pdf_dir/F7-2.pdf
- 「翻訳者がおこなうプリエディットの有効な手段」:
  https://www.anlp.jp/proceedings/annual_meeting/2020/pdf_dir/G2-4.pdf
- 古川弘子「女ことばと翻訳」:
  https://jaits.jpn.org/home/kaishi2013/01_furukawa.pdf
- 古川弘子「翻訳・非翻訳小説における女ことば」:
  https://www.jstage.jst.go.jp/article/its/17/0/17_1705/_article/-char/ja/
- 石原知英「テクストジャンルによる翻訳プロセスの違い」:
  https://jaits.jpn.org/home/kaishi2010/pdf/06_Ishihara.pdf
- 「日本語学を応用した英日翻訳者用教材冊子 OJT 実践報告」:
  https://www.jstage.jst.go.jp/article/iits/19/0/19_1910/_pdf/-char/ja
- 村田匡輝ほか「日本語テキストにおける読点位置の検出」:
  https://www.anlp.jp/proceedings/annual_meeting/2010/pdf_dir/D3-7.pdf
- Wang & Li 2025, PMLR — post-editing terjemahan ahli (istilah, kala,
  catatan teknis):
  https://proceedings.mlr.press/v278/wang25c.html
- 成田和弥ほか「誤り分析に基づく日本語事実性解析の課題抽出」:
  https://www.jstage.jst.go.jp/article/jnlp/22/5/22_397/_pdf
- JTF「翻訳品質評価ガイドライン」:
  https://www.jtf.jp/pdf/jtf_translation_quality_guidelines_v1.pdf
- JTF「日本語標準スタイルガイド」:
  https://www.jtf.jp/pdf/jtf_style_guide.pdf
- AAMT UTX Specification (glosarium UTX, konsistensi istilah):
  https://aamt.info/wp-content/uploads/2019/06/utx1.20-specification-e.pdf
- textlint / textlint-ja rules — referensi implementasi (panjang
  kalimat, ungkapan redundan, pengulangan kata, rantai partikel).

## 4. Yang TIDAK dipakai — dan alasannya

- **Alat humanizer GitHub** (fromleda/text-humanizer,
  anasu1/text-humanizer, lynote-ai/humanize-text): pipeline pengacak
  lintas bahasa untuk lolos detektor AI. Butuh API key DeepSeek
  (berbayar), tidak mengkalibrasi level JLPT. Jangan pasang.
- **Situs dan aplikasi apa pun**: sejak v1.1.0, tidak ada situs web
  yang dibuka dan tidak ada aplikasi yang direkomendasikan. Reikun,
  hifumi, kaiwa.live, dlut-nihongo-quiz, dan noken tidak diinstal dan
  tidak dipakai sebagai langkah kerja. Lihat `../jlpt/references/
  sources.md` untuk catatan asal-usul mereka sebagai data.
