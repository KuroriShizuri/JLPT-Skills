# Pola N3 ke Atas — Daftar yang Wajib Dihapus dari Teks N4

Setiap pola di bawah ini adalah penanda level di atas N4. Kalau muncul di
teks hasil, hapus dan ganti dengan padanan N4 (kolom kanan), atau tulis ulang
kalimatnya. Daftar ini juga dipakai `scripts/metrik.py` untuk deteksi otomatis.

Level final mengikuti tabel per-sumber (Bunpro sebagai penentu;
per-sumber: `jlpt/data/level-per-source.csv`). "N3+" tanpa angka berarti
"di atas N4, level pastinya belum diputuskan per pola" — bukan tebakan.
Tabel deteksi yang otoritatif ada di `scripts/metrik.py`.

## Tata bahasa

| Pola | Level final | Padanan N4 |
|---|---|---|
| 〜ざるを得ない | N2 | 〜なければならない |
| 〜かねる | N2 | 〜できない / 〜にくい |
| 〜ものだ (kebenaran umum) | N3 | 〜のだ / kalimat biasa |
| 〜わけだ | N3+ | 〜のだ |
| 〜に違いない | N3+ | 〜はずだ / 〜と思う |
| 〜てたまらない | N2 | とても〜たい / すごく〜 |
| 〜てしょうがない | N3+ | とても〜たい / すごく〜 |
| 〜ずにはいられない | N3 | 〜てしまう / tulis ulang |
| 〜ないわけにはいかない | N3+ | 〜なければならない |
| 〜おそれがある | N3+ | 〜かもしれない |
| 〜つつある | N3+ | 〜ている |
| 〜がち | N3+ | 〜ことが多い |
| 〜っぽい | N3+ | 〜みたい / 〜そうだ |
| 〜気味 | N3+ | 〜ぎみ → ちょっと〜 / 少し〜 |
| 〜ばかりだ | N3+ | 〜ているところだ → 〜ている |
| 〜うちに | N3+ | 〜あいだに / 〜前に |
| 〜次第 | N3+ | 〜したら、すぐに〜 / 〜てから |
| 〜一方だ | N3+ | 〜ばかりです → どんどん〜 |
| 〜かと思うと | N3+ | 〜と、すぐに〜 |
| 〜さえ | N3 | 〜も |
| 〜こそ | N3 | (hapus, atau 〜が) |
| 〜べきだ | N3 | 〜ほうがいい / 〜なければならない |
| 〜に決まっている | N3 | 〜はずだ / きっと〜 |
| 〜ようとする | N3 | 〜てみる / 〜する |
| 〜させん / 〜さねえ | lisan/slang, di luar JLPT | 〜させない / 〜しない |
| 〜とは限らない | N3+ | 〜とは言えない / 〜かもしれない |
| 〜にすぎない | N3+ | 〜だけだ / 〜だけです |
| 〜得る / 〜うる | N3+ | 〜ことができる |
| 〜っぱなし | N3+ | 〜まま / 〜たまま |
| 〜ついでに | N3+ | 〜ときに、〜も / 〜てから |
| 〜ものなら | N3+ | 〜たら / 〜れば |
| 〜ことだ (nasihat) | N3+ | 〜ほうがいい / 〜なければならない |
| 〜たらいいのに / 〜ばいいのに | N3+ | 〜たらよかった / 〜ばよかった |
| 〜せいで | N3+ | 〜ので / 〜から |
| 〜ことか | N3+ | (hapus, tulis ulang) |
| 〜ざま | N3+ | (hapus, tulis ulang) |
| 〜ぬきで | N3+ | 〜なしで |
| 〜ものか | N3+ | (hapus, tulis ulang) |
| 〜や否や | N1 | 〜とすぐに |
| 〜をめぐって | N2 | 〜について |
| 〜にわたって | N3+ | 〜のあいだ / 〜で |
| 〜かねない | N2 | 〜かもしれない |
| 〜ざるをえない | N2 | 〜なければならない |
| 〜てはじめて | N3+ | 〜てから、やっと〜 |
| 〜ないことには | N3+ | 〜なければ |
| 〜にしては | N3+ | 〜のに |
| 〜わりに | N3+ | 〜のに / 〜けど |

Catatan:
- もの sebagai kata benda biasa (食べるもの) BUKAN pola — hanya
  ものだ/ものです/もんだ/たものだ yang ditandai.
- よくも〜 BUKAN pola grammar — itu kosakata/adverbia (Bunpro vocab
  善くも), jadi tidak ada di tabel ini dan tidak dideteksi sebagai pola.
- さえ〜ば adalah entri terpisah (N3) — jangan samakan dengan さえ saja.

## Kosakata (contoh kata yang di atas N4 — ganti dengan kata N4)

| Kata N3+ | Padanan N4 |
|---|---|
| 曖昧 (あいまい) | はっきりしない |
| 妥協 (だきょう) | ゆずる / がまんする |
| 矛盾 (むじゅん) | 合わない |
| 獲得する (かくとくする) | 手に入れる / もらう |
| 実施する (じっしする) | 行う / する |
| 重要 (じゅうよう) | 大切 (たいせつ) |
| 不可欠 (ふかけつ) | 大切 / 必要 |
| 検討する (けんとうする) | 考える |
| 改善する (かいぜんする) | よくする |
| 影響 (えいきょう) | えいきょう → 作用 (juga N3; pakai 〜に影響する → 〜を変える / 〜のため) |
| 非常 (ひじょう) | とても |
| 確実 (かくじつ) | たしか / きっと |
| 恐らく (おそらく) | たぶん |
| 既に (すでに) | もう |
| 直ちに (ただちに) | すぐに |
| 全く (まったく) | 全然 (ぜんぜん) |
| 徐々に (じょじょに) | 少しずつ |
| 益々 (ますます) | もっと |
| 依然 (いぜん) | まだ |
| 敢えて (あえて) | わざわざ |
| 故に (ゆえに) | だから |
| 因みに (ちなみに) | ところで |

## Kanji yang biasa ditulis hiragana (jangan ditulis kanji)

ほとんど (殆ど), ぜひ (是非), たくさん (沢山), すこし (少し — 少し boleh
kanji, tetapi すこし lebih umum di teks santai), いろいろ (色々),
もちろん (勿論), たぶん (多分), きのう (昨日 — 昨日 boleh kanji),
きょう (今日 — 今日 boleh kanji), あした (明日 — 明日 boleh kanji),
とても, とっても, あまり, ぜんぜん, まったく, ちょっと, ずっと,
もっと, もう, まだ, すぐ, ゆっくり, はっきり, しっかり, たしかに.

Aturan praktis: kalau kata itu dalam kamus N4 biasanya muncul dalam hiragana
di buku pelajaran (Minna no Nihongo), tulis dalam hiragana.
