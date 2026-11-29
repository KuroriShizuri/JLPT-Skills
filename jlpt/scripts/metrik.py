#!/usr/bin/env python3
"""
metrik.py - pengukur gaya teks bahasa Jepang untuk skill jlpt.

Versi 2.0.1 (skill jlpt 2.0.1, 29 November 2026).

Level-aware: flag --level memilih level target (default N4).
    Routing V1 (ronde 3): satu fungsi kumulatif — semua pola yang
    levelnya DI ATAS target ditandai, di semua level (lisan/slang
    dan kuno di atas semua level JLPT, jadi ditandai di semua target).
    --level N5  -> pola N4/N3/N2/N1 + lisan/slang/kuno + kata N3+
    --level N4  -> pola N3/N2/N1 + lisan/slang/kuno + kata N3+
                  (sama seperti humanizer-jepang)
    --level N3  -> pola N2/N1 + lisan/slang/kuno
    --level N2  -> pola N1 + lisan/slang/kuno
    --level N1  -> lisan/slang/kuno saja

Mengukur, tanpa ambang keras (diagnostik, bukan vonis):
  - pola di atas level target yang terdeteksi (target: 0)
  - rasio kanji (karakter kanji / total karakter kana+kanji)
  - panjang kalimat: rata-rata, simpangan baku, % kalimat panjang (>60 karakter),
    % kalimat pendek (<15 karakter)
  - jumlah 私は per 1000 karakter
  - penghubung formal (さらに, そのため, したがって, つまり, また) per paragraf
  - partikel akhir kalimat (ね, よ, かな, さ, な)

Semua angka adalah diagnostik. Tidak ada ambang lolos/gagal: kalibrasi ambang
dari teks pembelajar sungguhan per level adalah pekerjaan lanjutan. Sampai
ada korpus itu, skrip hanya melaporkan angka dan temuan, dan keputusan
akhir ada di tangan pembaca.

Pakai:
    python3 metrik.py --level N4 berkas.txt
    python3 metrik.py --level N5 berkas.txt
    cat teks.txt | python3 metrik.py --level N3 -
"""

import argparse
import csv
import math
import os
import re
import sys

LEVEL_INFO = {
    "N5": {"kanji": "~80", "vocab": "~800", "label": "N5"},
    "N4": {"kanji": "~245", "vocab": "~1.500", "label": "N4"},
    "N3": {"kanji": "~610", "vocab": "~3.750", "label": "N3"},
    "N2": {"kanji": "~980", "vocab": "~6.000", "label": "N2"},
    "N1": {"kanji": "~2.210", "vocab": "~10.000", "label": "N1"},
}

# ---------------------------------------------------------------------------
# Penjaga (guard): fungsi (teks, awal, akhir) -> True artinya LEWATI temuan
# ini (positif palsu yang diketahui). Guard dipakai karena pencocokan
# potongan string tidak tahu batas kata.
# ---------------------------------------------------------------------------

def _prev(text, start, n=1):
    return text[start - n:start] if start >= n else ""


def _next(text, end, n=1):
    return text[end:end + n]


def guard_tara(text, start, end):
    # "はたらく" (bekerja) dan "あたらしい" (baru) mengandung "たら" —
    # bukan syarat 〜たら. Syarat 〜たら yang asli menempel pada bentuk-た
    # kata kerja, jadi huruf sebelumnya tidak pernah "は"/"あ" dan tidak
    # pernah di awal teks ("たらい", "たらふく" juga dilewati).
    # "でたらめ" (出鱈目, omong kosong) mengandung "たら" yang didahului
    # で dan diikuti め — bukan syarat. Syarat 〜たら yang asli tidak
    # pernah didahului で DAN diikuti め sekaligus (bentuk-た tidak
    # berakhiran で; "出たら目が..." didahului た, bukan で).
    # v2.0.1: guard diperluas untuk でたらめ (vektor detarame-n5.txt).
    if start == 0:
        return True
    if _prev(text, start) == "で" and _next(text, end) == "め":
        return True
    return _prev(text, start) in ("は", "あ")


def guard_nd(text, start, end):
    # "〜んだ" penjelas menempel pada bentuk dasar kata kerja (akhiran
    # う/く/ぐ/す/つ/ぬ/ぶ/む/る: 行くんだ, 話すんだ, 読むんだ), kata
    # sifat-i (い: 大きいんだ), な (な-adj/nomina + な: 学生なんだ),
    # atau bentuk lampau (た: 行ったんだ). Bentuk lampau kata kerja
    # む/ぶ/ぬ (読んだ, 飲んだ, 死んだ, 遊んだ, 呼んだ...) BUKAN 〜んだ
    # — huruf sebelumnya adalah batang kata kerja (よ/の/し/そ/...),
    # bukan akhiran bentuk dasar.
    # Batasan: batang kata kerja yang ditulis hiragana dan berakhiran
    # す/つ/う (すんだ, すすんだ, つつんだ, うんだ) masih lolos.
    # Bentuk berkanji (住んだ, 済んだ, 産んだ, 進んだ, 包んだ) TIDAK
    # ditandai — huruf sebelum んだ adalah kanji, di luar himpunan guard.
    # "なんだ" ambigu antara 何だ (seruan, mis. 「なんだと!?」) dan
    # な-adj + んだ penjelas — dicatat sebagai batasan.
    if start == 0:
        return True
    return _prev(text, start) not in ("う", "く", "ぐ", "す", "つ",
                                      "ぬ", "ぶ", "む", "る", "い",
                                      "な", "た")


def guard_naide(text, start, end):
    # "〜ないでください" adalah bentuk permintaan N5 (Minna bab 17) —
    # bukan 〜ないで (N4, Minna bab 34: "tanpa melakukan"). Lewati
    # "ないで" kalau diikuti "ください" / "下さい".
    return (_next(text, end, 4) == "ください"
            or _next(text, end, 3) == "下さい")


def guard_bakarida(text, start, end):
    # Pola N3 〜ばかりだ (hanabira N2; Bunpro N3) adalah "keadaan yang
    # berlanjut / kecenderungan negatif": Verb-てform + ばかり
    # (言ってばかりだ, 退屈してばかりだ; v2.0.1: てばかりいる /
    # てばかりいます / てばかりいた / てばかりいました / てばかりいて /
    # てばかりいない / てばかりいれば dan てばかりで ikut ditandai — entri
    # ばかりいる / ばかりいます / ばかりいた / ばかりいました / ばかりいて /
    # ばかりいない / ばかりいれば / ばかりで, guard yang sama). Bentuk lain tidak bisa dibedakan dari makna N4: 〜たばかり
    # (食べたばかりだ, "baru saja") dan Nばかり (雨ばかりだ, "hanya") —
    # keduanya TIDAK ditandai. Kata benda + ばかりだ (仕事の失敗ばかりだ)
    # juga tidak ditandai karena sama persis dengan Nばかり (N4).
    # Bentuk kamus + ばかりだ (増えるばかりだ, "makin...") TIDAK
    # terdeteksi (biasanya didaftar N2, belum terverifikasi).
    # Lihat level-per-source.md.
    if start == 0:
        return True
    return _prev(text, start) != "て"

def guard_te_shikata(text, start, end):
    # Batang "てしかたが" / "てしょうが" hanya untuk bentuk sopan dan
    # lampau (てしかたがありません, てしかたがなかった): lewati bila
    # diikuti "ない" — bentuk polos てしかたがない / てしょうがない
    # sudah dihitung entri penuhnya (tanpa guard ini terhitung ganda).
    return _next(text, end, 2) == "ない"


def guard_temo(text, start, end):
    # "とても" mengandung "ても" — bukan 〜ても.
    return _prev(text, start) == "と"


def guard_nara(text, start, end):
    # "習う" (ならう) dan "並ぶ" (ならぶ) mengandung "なら" —
    # bukan syarat 〜なら. Begitu juga "ならない" / "ならなかった" /
    # "ならず" / "ならぬ" / "ならん" — "なら" di situ bukan syarat.
    # (〜なければならない sudah putusan bundle N5, lihat
    # level-per-source; guard lama "なければ/なくては/なくちゃ"
    # DIHAPUS, diganti desain ini per validasi Opus ronde 1.)
    # Batasan: "なら" + "なんでも" dalam hiragana tidak terdeteksi
    # (false negative), dan "ならう" / "ならべる" dalam hiragana bisa
    # terdeteksi palsu — lihat README (bagian keterbatasan).
    return _next(text, end) in ("う", "ぶ", "な", "ず", "ぬ", "ん")




def guard_rashii(text, start, end):
    # "新しい" (あたらしい) mengandung "らしい" — bukan 〜らしい.
    return _prev(text, start, 2) == "あた"


def guard_hazu(text, start, end):
    # "はずす" (melepas) dan "はずれる" (lepas) mengandung "はず" —
    # bukan 〜はず.
    return _next(text, end) in ("す", "れ")


def guard_youda(text, start, end):
    # "不要" (ふよう) mengandung "ようだ" — bukan 〜ようだ.
    return _prev(text, start) == "ふ"


def guard_yasui_nikui(text, start, end):
    # "安い" (やすい = murah) dan "憎い" (にくい = dibenci) sama
    # persis dengan sufiks 〜やすい/〜にくい. Kata sifat mandiri
    # didahului partikel/awal kalimat; sufiks menempel pada batang
    # kata kerja. Lewati kalau didahului は/が/も/の/、/。/spasi
    # atau di awal teks.
    if start == 0:
        return True
    return _prev(text, start) in ("は", "が", "も", "の", "、", "。", " ", "\n")


def guard_you_ni_naru(text, start, end):
    # "必要になる" (ひつようになる) mengandung "ようになる" —
    # bukan perubahan kemampuan 〜ようになる.
    return _prev(text, start) == "つ"


def guard_monono(text, start, end):
    # "買い物" / "飲み物" / "食べ物" + の mengandung "ものの" —
    # bukan konjungsi 〜ものの.
    return _prev(text, start, 2) in ("買い", "飲み", "食べ")


def guard_nari(text, start, end):
    # "かなり", "いきなり", "となり" mengandung "なり" —
    # bukan 〜なり (N1).
    if _prev(text, start) in ("か", "き", "と"):
        return True
    # Kata kerja なる (N5!) dan なくなる mengandung "なり" di semua
    # bentuknya: なります/なりました (diikuti ま), ならない (ら),
    # なれ/なれば (れ), なろう (ろ), 連用形 〜になり、/〜なくなり、.
    if _next(text, end) in ("ま", "ら", "れ", "ろ"):
        return True
    if _prev(text, start) == "に":
        return True
    if _prev(text, start, 2) == "なく":
        return True
    # Renyoukei なる setelah i-adjective: 〜くなる (いたい -> いたくな
    # り, v2.0.3 §2.2). 〜くなった/〜くなります sudah tertangani (tidak
    # mengandung "なり" / diikuti ま). Batasan: 〜なり asli setelah kata
    # kerja-く (書くなり, 聞くなり) ikut tidak ditandai — trade-off yang
    # diterima karena なる jauh lebih sering muncul di teks N4 daripada
    # 〜なり.
    if _prev(text, start) == "く":
        return True
    return False


def guard_zaru(text, start, end):
    # "ざるを得ない" / "ざるをえない" adalah pola N2. Yang ditandai di
    # sini hanya "ざる" telanjang (kuno).
    nxt = _next(text, end, 3)
    return nxt.startswith("を得") or nxt.startswith("をえ")


def guard_maji(text, start, end):
    # "真面目" (まじめ) dan "まじない" (mantra) mengandung "まじ" —
    # bukan 〜まじ (kuno).
    return _next(text, end) in ("め", "な")


def guard_sae(text, start, end):
    # "〜さえ〜ば" sudah dilaporkan entri regex tersendiri — lewati "さえ"
    # polos kalau diikuti bentuk-ば (mis. さえなくなっていなければ).
    return re.match(r"[ぁ-ん]{1,12}ば", text[end:end + 13]) is not None


def guard_koso(text, start, end):
    # "こちらこそ" (juga そちらこそ/あちらこそ) adalah frasa sapaan —
    # jangan ditandai. "てこそ" (N2) dan "こそすれ" (N1) punya entri
    # sendiri, jadi "こそ" polos dilewati kalau didahului て atau
    # diikuti すれ.
    if _prev(text, start, 2) == "ちら":
        return True
    if _prev(text, start) == "て":
        return True
    return _next(text, end, 2) == "すれ"


def guard_monoda(text, start, end):
    # "本物だ" (ほんものだ) mengandung "ものだ" — bukan pola 〜ものだ.
    return _prev(text, start, 2) == "ほん"


def guard_monda(text, start, end):
    # "問題" (もんだい) mengandung "もんだ" — bukan pola 〜もんだ.
    # Bentuk 〜もんだ yang asli tidak pernah diikuti い.
    return _next(text, end) == "い"


def guard_beshi(text, start, end):
    # Artefak ekstraksi: "すべて失敗" yang terpotong furigananya
    # menjadi "すべしっぱい" mengandung "べし" — bukan 〜べし (kuno).
    # Bentuk 〜べし yang asli tidak pernah diikuti っ.
    return _next(text, end) == "っ"


# ---------------------------------------------------------------------------
# Daftar pola. Setiap entri: (pola, catatan, guard atau None).
# ---------------------------------------------------------------------------

# Pola N4 (ditandai saat target N5). Potongan string khas multi-karakter
# saja, supaya positif palsu minimal; guard menangani sisanya.
# Rujukan: references/level-n5.md dan
# humanizer-jepang/references/jlpt-n4-grammar.md.
N4_PATTERNS = [
    # 〜なければならない adalah N5 (Minna I Bab 17 "bentuk harus";
    # jpnotes pelajaran 06; JLPTsensei N5; nihongotojapan N5;
    # nihongofree N5; jlptopencatalogue N5) — putusan bundle v2.0.1
    # fix2, membatalkan perubahan Workstream A (Bunpro N4 + hanabira N4
    # kalah mayoritas 6 vs 2; lihat docs/bunpro-checks-v201.md).
    # Karena N5, pola ini TIDAK ada di daftar N4 ini — entri
    # なければならない + なければいけない dihapus di fix2.
    # Putusan bundle (lihat references/level-per-source.md):
    # 〜てはいけない adalah N5 (Bunpro 67; jpnotes pelajaran 05) —
    # DIHAPUS dari daftar ini, tidak ditandai. 〜なくてもいい adalah N4
    # (Bunpro 171; putusan: ikut Bunpro, walau jpnotes pelajaran 06
    # menaruhnya di N5).
    ("なくてもいい", "N4: 〜なくてもいい -> 〜なくてもいいです (Bunpro N4; jpnotes pelajaran 06 menaruhnya di N5 — putusan: ikut Bunpro)", None),
    ("てしまう", "N4: 〜てしまう -> 〜ました + とても", None),
    ("ておく", "N4: 〜ておく -> (hapus, tulis ulang N5)", None),
    ("てみる", "N4: 〜てみる -> 〜てください", None),
    ("てもらう", "N4: 〜てもらう -> 〜てください", None),
    ("てあげる", "N4: 〜てあげる -> 〜てください", None),
    ("てくれる", "N4: 〜てくれる -> 〜てください", None),
    ("かもしれない", "N4: 〜かもしれない -> 〜と思います", None),
    ("はず", "N4: 〜はず -> 〜と思います / 〜でしょう", guard_hazu),
    ("ようだ", "N4: 〜ようだ -> 〜と思います / 〜でしょう", guard_youda),
    ("らしい", "N4: 〜らしい -> 〜そうです / 〜と思います", guard_rashii),
    ("たら", "N4: 〜たら -> 〜とき / 〜てから", guard_tara),
    ("ても", "N4: 〜ても -> 〜けど / 〜が", guard_temo),
    ("なら", "N4: 〜なら -> 〜とき / 〜は", guard_nara),
    ("かどうか", "N4: 〜かどうか -> 〜か", None),
    ("という", "N4: 〜という -> 〜と", None),
    ("んだ", "N4: 〜んだ -> 〜です", guard_nd),
    ("のです", "N4: 〜のです -> 〜です", None),
    ("すぎる", "N4: 〜すぎる -> とても〜", None),
    ("やすい", "N4: 〜やすい -> 〜がかんたんです", guard_yasui_nikui),
    ("にくい", "N4: 〜にくい -> 〜がむずかしいです", guard_yasui_nikui),
    ("つもり", "N4: 〜つもり -> 〜たいです / 〜ます", None),
    ("ことにする", "N4: 〜ことにする -> 〜ます", None),
    ("ことになる", "N4: 〜ことになる -> 〜ました", None),
    ("ようにする", "N4: 〜ようにする -> 〜ます", None),
    ("ようと思う", "N4: 〜ようと思う -> 〜たいです / 〜と思います", None),
    ("ようになる", "N4: 〜ようになる -> 〜できます", guard_you_ni_naru),
    ("ほうがいい", "N4: 〜ほうがいい -> 〜てください", None),
    ("たがる", "N4: 〜たがる -> 〜たいです", None),
    ("てほしい", "N4: 〜てほしい -> 〜てください", None),
    ("てある", "N4: 〜てある -> 〜ています", None),
    ("ないで", "N4: 〜ないで -> 〜ません", guard_naide),
    ("ところだ", "N4: 〜ところだ -> 〜している / 〜する予定", None),
    ("ばよかった", "N4: 〜ばよかった -> 〜ませんでした + ざんねんです", None),
]

# Pola N3 ke atas (dari humanizer-jepang, references/jlpt-n3plus-flags.md).
# Ditandai saat target N4 dan N5. Catatan tiap entri memuat level finalnya
# (N3/N2/N1/lisan) — lihat references/level-per-source.md.
N3PLUS_PATTERNS = [
    # Putusan final: N2 (Bunpro 397). jpnotes pelajaran 44 menaruhnya di N3
    # (lihat references/level-per-source.md). Entri ini tetap di sini supaya
    # terdeteksi di target N4/N5; entri N2 di N2_PATTERNS menandainya di
    # target N3 dengan catatan "sumber berbeda".
    ("ざるを得ない", "N2: 〜ざるを得ない -> 〜なければならない", None),
    ("ざるを得ません", "N2: 〜ざるを得ません (bentuk sopan) -> 〜なければなりません", None),
    ("ざるをえません", "N2: 〜ざるをえません (bentuk sopan) -> 〜なければなりません", None),
    # Putusan final: N2 (Bunpro). Jangan dikacaukan dengan 〜かねない
    # ("bisa jadi buruk") — artinya berlawanan.
    ("かねる", "N2: 〜かねる (tidak bisa) -> 〜できない / 〜にくい", None),
    ("かねません", "N2: 〜かねません (bentuk sopan) -> 〜できません — bisa juga 〜かねない (bisa jadi buruk, N2), bedakan dari konteks", None),
    # Putusan final: N3 (Bunpro 223; JLPTsensei N3). Bentuk pola yang
    # ditandai: ものだ / ものです / もんだ / たものだ (たものだ tercakup
    # lewat potongan "ものだ"). Nomina biasa (食べるもの) TIDAK ditandai:
    # tidak ada entri "もの" telanjang, guard_monoda mengecualikan
    # 本物だ (ほんものだ), dan guard_monda mengecualikan 問題 (もんだい).
    ("ものだ", "N3: 〜ものだ -> 〜のだ / kalimat biasa", guard_monoda),
    ("ものです", "N3: 〜ものです -> 〜のです / kalimat biasa", None),
    ("もんだ", "N3: 〜もんだ -> 〜のだ / kalimat biasa", guard_monda),
    ("ものではない", "N2: 〜ものではない -> 〜ないほうがいい", None),
    ("わけだ", "N3: 〜わけだ -> 〜のだ", None),
    ("おかげで", "N3: 〜おかげで -> 〜から", None),
    ("に違いない", "N3: 〜に違いない -> 〜はずだ / 〜と思う", None),
    # Putusan final: N2 (Bunpro + JLPTsensei sepakat N2; jpnotes pelajaran
    # 57 menaruhnya di N3 — sumber berbeda, lihat level-per-source.md).
    # Dipindah dari N3: entri ini tetap di sini supaya terdeteksi di target
    # N4/N5; entri N2 di N2_PATTERNS menandainya di target N3.
    ("てたまらない", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", None),
    ("てしょうがない", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", None),
    ("てしょうが", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", guard_te_shikata),
    ("てしかたがない", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", None),
    ("てしかたが", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", guard_te_shikata),
    # Putusan final: N3 (Bunpro 315; jpnotes pelajaran 53). Dihapus dari
    # N1_PATTERNS — duplikasi N1 itu keliru.
    ("ずにはいられない", "N3: 〜ずにはいられない -> 〜てしまう / tulis ulang", None),
    ("ずにはいられません", "N3: 〜ずにはいられません (bentuk sopan) -> 〜てしまいます / tulis ulang", None),
    ("ないわけにはいかない", "N2: 〜ないわけにはいかない -> 〜なければならない", None),
    ("おそれがある", "N3: 〜おそれがある -> 〜かもしれない", None),
    ("つつある", "N2: 〜つつある -> 〜ている", None),
    ("がち", "N3: 〜がち -> 〜ことが多い", None),
    ("っぽい", "N3: 〜っぽい -> 〜ようだ (N4, Minna bab 47) / 〜そうだ", None),
    ("気味", "N3: 〜気味 -> ちょっと〜 / 少し〜", None),
    ("くせに", "N3: 〜くせに -> 〜のに", None),
    ("ばかりだ", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいる", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりで", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいます", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいた", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいました", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいて", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいない", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("ばかりいれば", "N3: 〜ばかりだ -> 〜ている", guard_bakarida),
    ("うちに", "N3: 〜うちに -> 〜あいだに / 〜前に", None),
    ("次第", "N2: 〜次第 -> 〜したら、すぐに〜", None),
    ("一方だ", "N2: 〜一方だ -> どんどん〜", None),
    ("かと思うと", "N2: 〜かと思うと -> 〜と、すぐに〜", None),
    ("とは限らない", "N3: 〜とは限らない -> 〜とは言えない", None),
    ("にすぎない", "N3: 〜にすぎない -> 〜だけだ", None),
    ("っぱなし", "N3: 〜っぱなし -> 〜まま / 〜たまま", None),
    ("ついでに", "N3: 〜ついでに -> 〜ときに、〜も", None),
    ("ものなら", "N2: 〜ものなら -> 〜たら / 〜れば", None),
    ("たらいいのに", "N3: 〜たらいいのに -> 〜たらよかった", None),
    ("ばいいのに", "N3: 〜ばいいのに -> 〜ばよかった", None),
    ("せいで", "N3: 〜せいで -> 〜ので / 〜から", None),
    ("かねない", "N2: 〜かねない (bisa jadi buruk) -> 〜かもしれない — lawan arti 〜かねる (tidak bisa, N2)", None),
    ("ざるをえない", "N2: 〜ざるをえない -> 〜なければならない", None),
    # Putusan final: N1 (Bunpro 864). Entri ini tetap di sini supaya
    # terdeteksi di target N4/N5; ada juga di N2_PATTERNS (target N3)
    # dan N1_PATTERNS (target N2).
    ("や否や", "N1: 〜や否や -> 〜とすぐに", None),
    # 〜べし: N1 (edewakaru dan elon.io menaruhnya N1; Bunpro tidak ditemukan
    # setelah 2 percobaan pencarian tajam, 29 Nov 2026 — lihat
    # references/level-per-source.md).
    # Dulu di ARCHAIC_PATTERNS sebagai "kuno"; dipindah ke sini supaya
    # terdeteksi di target N4/N5. Ada juga di N2_PATTERNS (target N3)
    # dan N1_PATTERNS (target N2).
    ("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", guard_beshi),
    # 〜ねばならない: N2 (hanabira N2; indeks grammar baris 644) —
    # putusan V2 ronde 3: dipindah dari N1 ke N2 (Opus menduga N2,
    # data lokal mendukung: hanabira N2). Ada juga di N2_PATTERNS;
    # entri di sini supaya terdeteksi di target N4/N5.
    ("ねばならない", "N2: 〜ねばならない -> 〜なければならない", None),
    # Putusan final: N2 (Bunpro 690; jpnotes pelajaran 67 N2). Entri ini
    # tetap di sini supaya terdeteksi di target N4/N5; ada juga di
    # N2_PATTERNS (target N3).
    ("をめぐって", "N2: 〜をめぐって -> 〜について", None),
    ("にわたって", "N2: 〜にわたって -> 〜のあいだ", None),
    # 〜に伴って: N3 (jpnotes N3; indeks grammar baris 596). Dulu di
    # N2_PATTERNS (target N3) — dipindah ke sini supaya TIDAK lagi
    # ditandai di target N3 (di target N3 pola N3 diizinkan).
    ("に伴って", "N3: 〜に伴って -> 〜につれて", None),
    # Putusan final: さえ N3 (Bunpro). 〜さえ〜ば dicocokkan DULU lewat
    # regex (N3PLUS_REGEX) supaya penjelasannya benar — mis. kamishibai
    # 私の剣さえなくなっていなければ adalah さえ〜ば; guard_sae mencegah
    # entri "さえ" polos ikut menghitung kemunculan yang sama.
    ("さえ", "N3: 〜さえ -> 〜も", guard_sae),
    # Putusan final: こそ N3 (Bunpro; JLPTsensei N3; jpnotes pelajaran 52).
    # Turunan: てこそ = N2, こそすれ〜ない = N1 (entri sendiri di sini).
    # こちらこそ adalah frasa sapaan — TIDAK ditandai (guard_koso).
    ("てこそ", "N2: 〜てこそ -> 〜てはじめて", None),
    ("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", None),
    ("こそ", "N3: 〜こそ -> (hapus, atau 〜が)", guard_koso),
    ("てたまり", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", None),
    # 〜べきだ: N3 — terverifikasi Bunpro N3 (pencarian web 28 Nov 2026,
    # judul halaman "べき (JLPT N3) | Bunpro"); jpnotes pelajaran 56 N3;
    # hanabira N3 (#95).
    ("べき", "N3: 〜べきだ -> 〜ほうがいい / 〜なければならない", None),
    ("に決まって", "N3: 〜に決まっている -> 〜はずだ / きっと〜", None),
    # Putusan final: 〜させん adalah ん-negation = "lisan/slang, di luar
    # JLPT" (Bunpro ん Slang N0) — bukan bentuk kuno. Bentuk ぬ klasik
    # (させぬ) adalah N2 (entri sendiri di bawah). Bentuk ねえ-contraction
    # (逃がさねえ) dicocokkan lewat regex (N3PLUS_REGEX).
    ("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation, mis. 逃がさん) -> 〜させない", None),
    ("させぬ", "N2: 〜させぬ (bentuk ぬ klasik) -> 〜させない", None),
    # よくも DIHAPUS dari detektor (putusan final): itu kosakata/adverbia
    # (Bunpro vocab 善くも), bukan pola tata bahasa. Disebut di SKILL.md
    # sebagai kosakata, tidak dideteksi.
    ("にあたって", "N2: 〜にあたって -> 〜ときに", None),
    ("に先立って", "N2: 〜に先立って -> 〜前に", None),
    ("にかけて", "N3: 〜にかけて -> 〜のあいだ", None),
    ("せいか", "N3: 〜せいか -> 〜からかもしれない", None),
    ("ずに", "N3: 〜ずに -> 〜ません", None),
]

# Pola regex N3+ (bentuk kata kerja yang berubah-ubah).
N3PLUS_REGEX = [
    # Bentuk volitional + と + kata kerja (〜ようとする, N3 — Bunpro 267,
    # JLPTsensei N3, jpnotes pelajaran 44). Bukan 〜ようと思う (N4) atau 〜ようと考える —
    # lookahead mengecualikan 思/考. Varian volitional + と + kata kerja lain
    # (強くなろうと努力した, tanpa する) ikut terdeteksi — varian ini
    # belum terverifikasi (lihat references/level-per-source.md).
    (r"[おこそとのほもよろごぞどぼぽ]うと(?![思考])", "N3: 〜ようとする -> 〜てみる / 〜する"),
    # 〜さえ〜ば (N3): dicocokkan dulu supaya penjelasannya benar — lihat
    # guard_sae pada entri "さえ" di atas.
    (r"さえ[ぁ-ん]{1,12}ば", "N3: 〜さえ〜ば -> 〜も〜ば"),
    # 〜ねえ contraction (lisan/slang, di luar JLPT): bentuk-ない yang
    # berkontraksi menjadi ねえ (mis. 逃がさねえ). Kelas huruf di depan
    # ねえ dibatasi akhiran batang-ない (baris-a) supaya interjeksi "ねえ"
    # tidak ikut terdeteksi — teruji: kamishibai hanya cocok 2x, keduanya
    # 逃がさねえ yang asli.
    (r"[かさたなはまやらわがざだばぱ]ねえ", "lisan/slang, di luar JLPT: 〜ねえ (mis. 逃がさねえ) -> 〜ない"),
]

# Kosakata di atas N4 (dari humanizer-jepang, references/jlpt-n3plus-flags.md).
# Ditandai saat target N4 dan N5.
N3PLUS_WORDS = [
    ("曖昧", "N3: 曖昧 -> はっきりしない", None),
    ("妥協", "N3: 妥協 -> ゆずる / がまんする", None),
    ("矛盾", "N3: 矛盾 -> 合わない", None),
    ("獲得", "N3: 獲得する -> 手に入れる / もらう", None),
    ("実施", "N3: 実施する -> 行う / する", None),
    ("重要", "N3: 重要 -> 大切", None),
    ("不可欠", "N3: 不可欠 -> 大切 / 必要", None),
    ("検討", "N3: 検討する -> 考える", None),
    ("改善", "N3: 改善する -> よくする", None),
    ("非常", "N3: 非常 -> とても", None),
    ("確実", "N3: 確実 -> たしか / きっと", None),
    ("恐らく", "N3: 恐らく -> たぶん", None),
    ("既に", "N3: 既に -> もう", None),
    ("直ちに", "N3: 直ちに -> すぐに", None),
    ("徐々に", "N3: 徐々に -> 少しずつ", None),
    ("益々", "N3: 益々 -> もっと", None),
    ("依然", "N3: 依然 -> まだ", None),
    ("敢えて", "N3: 敢えて -> わざわざ", None),
    ("故に", "N3: 故に -> だから", None),
    ("因みに", "N3: 因みに -> ところで", None),
    ("殆ど", "kanji: 殆ど -> ほとんど (hiragana)", None),
    ("是非", "kanji: 是非 -> ぜひ (hiragana)", None),
    ("沢山", "kanji: 沢山 -> たくさん (hiragana)", None),
    ("勿論", "kanji: 勿論 -> もちろん (hiragana)", None),
    ("多分", "kanji: 多分 -> たぶん (hiragana)", None),
]

# Pola N2 (ditandai saat target N3). Rujukan: references/level-n2-n1.md,
# jpnotes pelajaran 59–75.
N2_PATTERNS = [
    ("をきっかけに", "N2: 〜をきっかけに -> 〜から / 〜ので", None),
    # Putusan final: N2 (Bunpro 690; jpnotes pelajaran 67 N2).
    ("をめぐって", "N2: 〜をめぐって -> 〜について", None),
    ("に応じて", "N2: 〜に応じて -> 〜によって", None),
    ("に際して", "N2: 〜に際して -> 〜ときに", None),
    ("を問わず", "N2: 〜を問わず -> 〜でも", None),
    ("にもかかわらず", "N2: 〜にもかかわらず -> 〜のに / 〜けど", None),
    ("ものの", "N2: 〜ものの -> 〜けど / 〜のに", guard_monono),
    ("ものか", "N2: 〜ものか -> (hapus, tulis ulang)", None),
    ("わけがない", "N2: 〜わけがない -> 〜はずがない", None),
    ("はずがない", "N2: 〜はずがない -> 〜と思う", None),
    # Putusan final: N1 (Bunpro 864).
    ("や否や", "N1: 〜や否や -> 〜とすぐに", None),
    # 〜べし: N1 (lihat references/level-per-source.md). Ada juga di
    # N3PLUS_PATTERNS (target N4/N5) dan N1_PATTERNS (target N2).
    ("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", guard_beshi),
    # 〜ねばならない: N2 (hanabira N2) — ada juga di N3PLUS_PATTERNS.
    # Dipindah dari N1_PATTERNS (V2 ronde 3).
    ("ねばならない", "N2: 〜ねばならない -> 〜なければならない", None),
    # Putusan final (lihat references/level-per-source.md): pola-pola N2/N1
    # yang juga ada di N3PLUS_PATTERNS (supaya terdeteksi di target N4/N5).
    ("ざるを得ない", "N2: 〜ざるを得ない -> 〜なければならない (sumber berbeda: jpnotes pelajaran 44 menaruhnya di N3)", None),
    ("ざるを得ません", "N2: 〜ざるを得ません (bentuk sopan) -> 〜なければなりません", None),
    ("ざるをえない", "N2: 〜ざるをえない -> 〜なければならない (sumber berbeda: jpnotes pelajaran 44 menaruhnya di N3)", None),
    ("ざるをえません", "N2: 〜ざるをえません (bentuk sopan) -> 〜なければなりません", None),
    ("かねる", "N2: 〜かねる (tidak bisa) -> 〜できない / 〜にくい", None),
    ("かねません", "N2: 〜かねません (bentuk sopan) -> 〜できません — bisa juga 〜かねない (bisa jadi buruk, N2), bedakan dari konteks", None),
    ("てたまらない", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", None),
    ("てたまり", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", None),
    ("てしょうがない", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", None),
    ("てしょうが", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", guard_te_shikata),
    ("てしかたがない", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", None),
    ("てしかたが", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", guard_te_shikata),
    ("させぬ", "N2: 〜させぬ (bentuk ぬ klasik) -> 〜させない", None),
    ("てこそ", "N2: 〜てこそ -> 〜てはじめて", None),
    ("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", None),
    ("にあたって", "N2: 〜にあたって -> 〜ときに", None),
    ("に先立って", "N2: 〜に先立って -> 〜前に", None),
    ("かと思うと", "N2: 〜かと思うと -> 〜と、すぐに〜", None),
    ("つつある", "N2: 〜つつある -> 〜ている", None),
    ("ないわけにはいかない", "N2: 〜ないわけにはいかない -> 〜なければならない", None),
    ("にわたって", "N2: 〜にわたって -> 〜のあいだ", None),
    ("ものではない", "N2: 〜ものではない -> 〜ないほうがいい", None),
    ("ものなら", "N2: 〜ものなら -> 〜たら / 〜れば", None),
    ("一方だ", "N2: 〜一方だ -> どんどん〜", None),
    ("次第", "N2: 〜次第 -> 〜したら、すぐに〜", None),
]

# Pola N1 (ditandai saat target N2). Rujukan: references/level-n2-n1.md,
# jpnotes pelajaran 76–92.
N1_PATTERNS = [
    ("んばかり", "N1: 〜んばかり -> 〜そうだ / 〜みたいだ", None),
    ("んがため", "N1: 〜んがため -> 〜ために", None),
    ("と相まって", "N1: 〜と相まって -> 〜と一緒に / 〜も", None),
    ("をよそに", "N1: 〜をよそに -> 〜を無視して", None),
    ("ならでは", "N1: 〜ならでは -> 〜だけの", None),
    ("とはいえ", "N1: 〜とはいえ -> 〜けど / 〜のに", None),
    ("といえども", "N1: 〜といえども -> 〜ても / 〜のに", None),
    ("ないまでも", "N1: 〜ないまでも -> 〜なくても", None),
    # 〜ずにはいられない DIHAPUS dari daftar ini (putusan final: N3,
    # Bunpro 315) — hanya ada di N3PLUS_PATTERNS.
    ("まじき", "N1: 〜まじき -> 〜てはいけない", None),
    ("べからざる", "N1: 〜べからざる -> 〜てはいけない", None),
    ("んとする", "N1: 〜んとする -> 〜ようとする", None),
    ("ようがない", "N1: 〜ようがない -> 〜できない", None),
    ("べく", "N1: 〜べく -> 〜ために", None),
    ("べからず", "N1: 〜べからず -> 〜てはいけない", None),
    ("かたがた", "N1: 〜かたがた -> 〜と一緒に", None),
    ("なり", "N1: 〜なり -> 〜とすぐに", guard_nari),
    ("てやまない", "N1: 〜てやまない -> 〜と願っている", None),
    ("をもって", "N1: 〜をもって -> 〜で", None),
    # Putusan final: 〜や否や N1 (Bunpro 864); 〜こそすれ〜ない N1.
    ("や否や", "N1: 〜や否や -> 〜とすぐに", None),
    # 〜べし: N1 (lihat references/level-per-source.md). Ada juga di
    # N3PLUS_PATTERNS (target N4/N5) dan N2_PATTERNS (target N3).
    ("べし", "N1: 〜べし -> 〜べきだ / 〜なければならない", guard_beshi),
    ("こそすれ", "N1: 〜こそすれ〜ない -> (hapus, tulis ulang)", None),
]

# Bentuk kuno / non-JLPT (ditandai saat target N1 saja).
ARCHAIC_PATTERNS = [
    # Putusan final: 〜させん dan 〜さねえ adalah "lisan/slang, di luar
    # JLPT" (Bunpro ん Slang N0) — bukan kuno — tetapi tetap ditandai di
    # target N1 karena di luar JLPT.
    ("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation) -> 〜させない", None),
    ("さねえ", "lisan/slang, di luar JLPT: 〜さねえ (ねえ-contraction, mis. 逃がさねえ) -> 〜さない", None),
    ("ざる", "kuno: 〜ざる -> 〜ない", guard_zaru),
    ("まじ", "kuno: 〜まじ -> 〜ないだろう", guard_maji),
]

FORMAL_CONNECTORS = ["さらに", "そのため", "したがって", "つまり", "また"]
FINAL_PARTICLES = ["ね", "よ", "かな", "さ", "な"]

KANJI_RE = re.compile(r"[\u4e00-\u9fff]")
HIRAGANA_RE = re.compile(r"[\u3040-\u309f]")
KATAKANA_RE = re.compile(r"[\u30a0-\u30ff]")
SENTENCE_END_RE = re.compile(r"[。！？\n]+")


def split_sentences(text):
    parts = SENTENCE_END_RE.split(text)
    return [p.strip() for p in parts if p.strip()]


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))


def rhythm_sentences(text):
    """Kalimat untuk metrik ritme — CERMIN dari rhythm_sentences() di
    humanizer-jepang/scripts/metrik.py (algoritme yourbright): buang blok
    kode + marka markdown, pecah di 。！？, simpan yang >= 2 karakter.
    TIDAK pecah di baris baru. Ketiga implementasi (jlpt Python, humanizer
    Python, Rust) harus memberi angka yang sama pada teks yang sama."""
    t = re.sub(r"```.*?```", "", text, flags=re.S)
    t = re.sub(r"`[^`]*`", "", t)
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"[*_>|]", "", t)
    parts = re.split(r"(?<=[。！？])", t)
    return [s.strip() for s in parts if len(s.strip()) >= 2]


def rhythm_metrics(text):
    """4 metrik yourbright (1.105 artikel manusia vs 1.105 artikel Claude).
    CERMIN dari humanizer-jepang/scripts/metrik.py: hanya diagnostik,
    TIDAK PERNAH jadi temuan di skill ini (temuan CV hanya ada di
    humanizer metrik.py, bila CV < 0,70 pada >= 10 kalimat). Di bawah 3
    kalimat CV dilaporkan 0,00. Lihat ai-tells-jepang.md bagian F5 untuk
    benchmark dan alasan ambangnya."""
    ss = rhythm_sentences(text)
    n = len(ss)
    lengths = [len(s) for s in ss]
    mean_len = mean(lengths) if lengths else 0.0
    cv = (sd(lengths) / mean_len) if n >= 3 and mean_len else 0.0
    nonspace = len(re.sub(r"\s", "", text)) or 1
    period = text.count("。") / nonspace * 1000
    comma = text.count("、") / n if n else 0.0
    chars = [c for c in text if not c.isspace()]
    hira = (sum(1 for c in chars if "぀" <= c <= "ゟ") / len(chars)) if chars else 0.0
    return {"n_sentences": n, "mean_length": round(mean_len, 1),
            "sent_len_cv": round(cv, 2), "period_per_1k": round(period, 1),
            "comma_per_sent": round(comma, 2),
            "hiragana_ratio": round(hira, 2)}


def count_pattern(text, pattern, guard):
    """Hitung kemunculan potongan string, lewati yang kena guard."""
    n = 0
    start = 0
    while True:
        i = text.find(pattern, start)
        if i < 0:
            break
        if guard is None or not guard(text, i, i + len(pattern)):
            n += 1
        start = i + len(pattern)
    return n


def _regex_findings(text_flat, level):
    """Temuan regex (〜ようとする, 〜さえ〜ば, 〜ねえ-contraction).
    〜ようとする / 〜さえ〜ば adalah N3 — hanya di target N5/N4.
    〜ねえ adalah lisan/slang — di semua target. Kecocokan \"さねえ\"
    dilewati di sini karena entri literal さねえ (ARCHAIC_PATTERNS)
    sudah menghitungnya (tanpa skip ini, さねえ terhitung 2x)."""
    out = []
    for pat, note in N3PLUS_REGEX:
        lab = label_of(note)
        if lab == "N3" and level not in ("N5", "N4"):
            continue
        hits = []
        for m in re.finditer(pat, text_flat):
            start, end = m.start(), m.end()
            # Saring positif palsu yang diketahui:
            # - "いもうと" (furigana 妹) mengandung "もうと"
            # - "とうとう" (akhirnya) mengandung "とうと"
            if m.group() == "もうと" and start > 0 and text_flat[start - 1] == "い":
                continue
            if m.group() == "とうと" and end < len(text_flat) and text_flat[end] == "う":
                continue
            # "さねえ" sudah dihitung entri literalnya — jangan ganda.
            if lab == "slang" and m.group() == "さねえ":
                continue
            hits.append(m.group())
        if hits:
            out.append((len(hits), note))
    return out


def _collect_from_lists(text_flat, lists):
    out = []
    for lst in lists:
        for pat, note, guard in lst:
            n = count_pattern(text_flat, pat, guard)
            if n:
                out.append((n, note))
    return out


# ---------------------------------------------------------------------------
# Routing V1 (ronde 3): SATU fungsi kumulatif, table-driven.
# Dulu collect_findings memakai cabang per-level yang hardcoded
# (N5 membaca [N4, N3PLUS, N3PLUS_WORDS], N4 membaca [N3PLUS,
# N3PLUS_WORDS], N3 membaca [N2], N2 membaca [N1], N1 membaca
# [ARCHAIC]) — akibatnya 32 pola N2/N1 yang tidak ada di N3PLUS
# tidak pernah ter-flag di N5/N4/N3 (bug A, validasi Opus ronde 3).
# Sekarang: level tiap entri dibaca dari awalan catatannya
# ("N1:".."N5:", "lisan/slang", "kuno:"), dan sebuah entri ditandai
# kalau levelnya DI ATAS target. Daftar-daftar tetap apa adanya
# (duplikasi N2/N1 di N3PLUS dipertahankan — checker memaksa semua
# salinan satu pola membawa label yang sama, jadi duplikasi tidak
# lagi bisa menyebabkan bug routing). N3PLUS_WORDS tetap hanya
# dibaca di N5/N4 (kosakata, bukan pola tata bahasa).
# ---------------------------------------------------------------------------

_LEVEL_RANK = {"N5": 1, "N4": 2, "N3": 3, "N2": 4, "N1": 5,
               "slang": 6, "kuno": 6}


def label_of(note):
    """Ambil label level dari awal string catatan."""
    for prefix in ("N1", "N2", "N3", "N4", "N5"):
        if note.startswith(prefix + ":"):
            return prefix
    if note.startswith("lisan/slang"):
        return "slang"
    if note.startswith("kuno:"):
        return "kuno"
    if note.startswith("kanji:"):
        return "kanji"
    return "?"


FINDINGS_HEADER = {
    "N5": "--- pola N4+ terdeteksi (target: 0) ---",
    "N4": "--- pola N3+ terdeteksi (target: 0) ---",
    "N3": "--- pola N2+ terdeteksi (target: 0) ---",
    "N2": "--- pola N1+ terdeteksi (target: 0) ---",
    "N1": "--- bentuk kuno / non-JLPT terdeteksi (target: 0) ---",
}


# ---------------------------------------------------------------------------
# Deteksi kata dari data/vocab-combined-index.csv (v2.0.3, §2.1).
# Dulu deteksi kata hanya memeriksa daftar kurasi N3PLUS_WORDS (25 kata)
# sehingga "0 temuan kata" tidak berarti teks bersih — probe 14 kalimat
# penuh kata N3 (挑戦, 尊敬, 治療, ...) memberi 0 temuan. Sekarang kata
# juga dibaca langsung dari indeks gabungan (14.995 kata) dan level
# per-sumber dilaporkan di catatan.
#
# Aturan masuk daftar flag (daftar per-sumber mentah itu berisik: ia
# mencantumkan kata umum seperti ありがとう di N3 dan さん di N1,
# karena daftar itu mencatat "kata yang muncul di materi level ini",
# bukan "kata yang levelnya ini"):
#   - panjang >= 2 (kata 1 huruf cocok di mana-mana);
#   - tercantum di >= 2 dari 3 sumber level (bluskyo/elzup/kaiwa);
#   - SEMUA level yang tercantum >= N3 (satu sumber N5/N4 = veto);
#   - tidak ada di daftar kurasi N3PLUS_WORDS (catatan kurasi — dengan
#     saran tulis ulang — tetap berwenang, tanpa hitung ganda);
#   - tidak sama persis dengan pola literal, dan tidak ada di daftar
#     pengecualian substring (12 kata yang string-nya merupakan
#     substring pola — mis. どうか di かどうか, しまう di てしまう,
#     かもしれない; daftar statis supaya kedua berkas memakai daftar
#     flag yang sama — lihat _CSV_WORD_SUBSTRING_DENYLIST);
#   - tidak punya minna_lesson di bacaan mana pun (kata di Minna
#     Bab 1-50 = silabus N5/N4, jadi tidak mungkin di atas N4; level
#     dan minna digabung PER KATA lintas bacaan, bukan per baris —
#     satu bacaan yang bilang N5/N4 mem-veto seluruh kata);
#   - bukan さん (sufiks kehormatan, tidak pernah berdiri sendiri;
#     daftar N1 memuatnya untuk konteks keigo, bukan sebagai kosakata).
# Label utama = level tersulit lintas sumber; catatan memuat level
# per-sumber, mis. "N1: 挑戦 [bluskyo N1, elzup N3]".
# Hasil: 5.638 kata masuk daftar flag (diukur 29 Nov 2026; tes regresi
# v203_regression.py mengunci angka ini).
#
# Penjaga saat mencocokkan (pencocokan permukaan tidak tahu batas kata):
#   - tumpang-tindih: lewati bila kemunculan ini bertumpang-tindih
#     dengan kata lain yang sama-panjang atau lebih panjang dari
#     himpunan veto — kata flag, kata kurasi, literal pola, dan kata
#     yang sudah dikenal (lihat _CSV_WORD_KNOWN). Dulu himpunan veto
#     adalah SEMUA baris CSV (13.107 ekspresi) tanpa filter, sehingga
#     bentuk infleksi kata flag (応援します, 応援する, 協力します)
#     ikut mem-veto kata flag itu sendiri (F-A-1); veto kini
#     menghormati kriteria keandalan yang sama dengan flag.
#     Contoh yang tetap dijaga: 不可 di 不可欠, さん di たくさん,
#     施す di 実施する, 日本 di 日本語, スター di モンスター.
#   - batang kata kerja: lewati bila kata berakhiran kana baris-i/e dan
#     langsung diikuti ま/た/て/な/る/、/。/！/？/」/』/）/… (読みました,
#     考えた, 教えて, 食べない, 教える, 行き、, 行き。). 〜なり asli
#     setelah kata kerja-く ikut tidak ditandai (lihat guard_nari).
#     Pengecualian: kata non-verba yang diketahui (ごめんなさい)
#     tidak ditekan oleh pemisah kalimat (F-AF-1).
#   - baris furigana: sebelum diratakan, baris yang hanya berisi
#     bacaan hiragana ber-spasi (artefak ekstraksi PDF) dibuang
#     (lihat _ratakan_teks) — kalau tidak, fragmen bacaan ikut
#     dipindai sebagai kata (あら di あらわ, えい di ねえいっしょ).
# Kata dihitung pada teks tanpa spasi (seperti pola) supaya ekstraksi
# furigana ber-spasi tidak memecah kata. Bila CSV tidak ditemukan,
# deteksi kata kembali ke daftar kurasi saja (peringatan ke stderr).
# ---------------------------------------------------------------------------

_RANK_LABEL = {v: k for k, v in _LEVEL_RANK.items()
               if len(k) == 2 and k.startswith("N")}
_CSV_WORD_SOURCES = (("bluskyo", "level_bluskyo"),
                     ("elzup", "level_elzup"),
                     ("kaiwa", "level_kaiwa"))
_CSV_WORD_STEM_END = set("いきぎしちにひみりえけげせてねへめれ")
_CSV_WORD_STEM_NEXT = set("またてなる") | set("、。！？」』）…")
# Pemisah kalimat di dalam _CSV_WORD_STEM_NEXT (、。！？」』）…).
# Kata non-verba yang diketahui dikecualikan dari aturan pemisah
# SAJA — bukan dari deteksi, bukan dari guard kelanjutan infleksi
# (ま/た/て/な/る). ごめんなさい (F-AF-1): frasa baku/interjeksi yang
# tidak pernah menjadi batang kata kerja, jadi ごめんなさい。/、/」
# /！ harus tetap ter-flag. Batasan yang diketahui: kata non-verba
# lain yang berakhiran kana baris-i/e (mis. i-adjective 悔しい。)
# masih ikut tertekan bila diikuti pemisah — memperbaiki kelas itu
# butuh data POS per kata, di luar ronde ini (lihat manifest
# v203-A-fix2). Keterbatasan terkait: kata flag na-adjective yang
# berakhiran kana baris-i/e (mis. でたらめ N2) tidak ter-flag bila
# diikuti な (でたらめです = 1, でたらめな話です = 0) — な ada di
# _CSV_WORD_STEM_NEXT, jadi kata itu dibaca sebagai batang verba.
# Kelas yang sama: perbaikannya juga butuh data POS per kata.
# Daftar ini minimal dan per-kasus, seperti お.
_CSV_WORD_STEM_SEPARATORS = set("、。！？」』）…")
_CSV_WORD_STEM_SEPARATOR_EXEMPT = frozenset({"ごめんなさい"})
# Kata yang sudah dikenal sebagai kata mandiri dan mengandung fragmen
# kata-flag sebagai substring permukaan (F-A-4): モンスター (スター),
# 考え直す / 考え込む (考え). Daftar kurasi minimal — tiap entri adalah
# kata kamus yang sudah diverifikasi per-kasus; BUKAN turunan massal
# dari CSV (itu justru cacat F-A-1: bentuk infleksi kata flag seperti
# 応援します/協力します TIDAK ada di sini dan tetap di-flag).
# Batasan yang diketahui: pencocokan permukaan tidak bisa membedakan
# kata majemuk yang dileksikalisasi (考え直す) dari gabungan yang
# transparan (助け合う) — daftar ini hanya memuat kasus yang sudah
# diverifikasi EGM sebagai noise; sisanya didokumentasikan sebagai
# keterbatasan pencocokan permukaan (lihat manifest v203-A-fix1).
# Bentuk renyoukei (batang 〜ます/〜て/〜た) dari kata kerja majemuk di
# atas juga didaftar — teks narasi memakai bentuk infleksi
# (考え直しました), bukan bentuk kamus, sehingga bentuk kamus saja
# tidak mem-veto (F-A-4: 考え直しました lolos karena teksnya
# 考え直し, bukan 考え直す). Bentuk lain (mizenkei 考え直さ- dsb.)
# tidak ada di daftar — keterbatasan yang didokumentasikan.
# F-AF-2: 簡単に (単に), 気持ち (持ち), 第一部 (一部) — kata mandiri
# yang mengandung fragmen kata-flag. Hanya bentuk ini yang didaftar:
# 簡単な/簡単だ tidak mengandung 単に, 気持ち tidak punya infleksi
# lain yang mengandung 持ち, 第一部 kata benda tanpa infleksi.
# ただ/なお lintas-batas TIDAK diperbaiki di sini (butuh matcher
# sadar-batas — lihat manifest v203-A-fix2).
_CSV_WORD_KNOWN = frozenset({"モンスター", "考え直す", "考え込む",
                             "考え直し", "考え込み",
                             "簡単に", "気持ち", "第一部"})
_CSV_WORD_SUFFIX_DENYLIST = frozenset({"さん"})
# Kata yang string-nya merupakan substring pola tata bahasa (atau pola itu
# sendiri): fenomena sudah dihitung detektor pola — mis. どうか di
# かどうか, しまう di てしまう, かもしれない (pola N4 di jlpt; humanizer
# tidak punya daftar N4, jadi dicantumkan eksplisit supaya kedua alat
# memakai daftar flag yang sama). Daftar statis — bila pola berubah,
# periksa ulang daftar ini.
_CSV_WORD_SUBSTRING_DENYLIST = frozenset({
    "うがい", "かもしれない", "がる", "しまう", "どうか", "きっかけ",
    "しょうがない", "たまらない", "ついで", "一方", "違い", "違いない",
})

_vocab_index_cache = None


def _vocab_csv_path():
    """Cari data/vocab-combined-index.csv relatif terhadap berkas ini."""
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, "..", "data", "vocab-combined-index.csv"),
                 os.path.join(here, "..", "..", "jlpt", "data",
                              "vocab-combined-index.csv")):
        if os.path.isfile(cand):
            return cand
    return None


def _baris_furigana(baris):
    """True bila baris ini baris furigana (artefak ekstraksi PDF).

    Baris furigana = bacaan hiragana kata kanji, ditulis ber-spasi
    antar-morfem (mis. "おうさま こくみん む あらわ ほうこく う
    にんむ まえ" — bacaan dari "王様：「国民から…現れた…").
    Ciri: tanpa kanji/katakana/Latin/angka, tanpa tanda baca kalimat
    (。！？、), seluruhnya hiragana + spasi (+ ー untuk vokal panjang).
    Baris naskah asli tidak pernah cocok: kalimat asli memakai kanji
    atau tanda baca, dan bahasa Jepang tulis normal tidak memakai spasi
    antar-kata. Batasan: baris hiragana ber-spasi yang ditulis pengguna
    sendiri (mis. pemula yang menulis "わたし は がくせい です" tanpa 。)
    ikut terbuang — itu harga yang diterima demi vektor kamishibai yang
    berasal dari ekstraksi PDF; teks normal (dengan 。) tidak kena.
    """
    s = baris.strip()
    if not s or (" " not in s and "\t" not in s):
        return False
    if re.search(r"[\u4e00-\u9fffA-Za-z0-9]", s):
        return False
    if re.search(r"[\u30a0-\u30ff]", s.replace("\u30fc", "")):
        return False
    if re.search(r"[。！？、]", s):
        return False
    if not re.search(r"[\u3040-\u309f]", s):
        return False
    if re.search(r"[^\u3040-\u309f\s\u3000\x0c\u30fc]", s):
        return False
    return True


def _ratakan_teks(text):
    r"""Buang baris furigana, lalu hapus semua spasi/baris baru.

    Pengganti re.sub(r"\s+", "", text) di semua titik perataan teks.
    Tanpa ini, fragmen bacaan ikut dipindai sebagai kata (F-A-4:
    あら×3 di あらわ, えい×1 di ねえいっしょ — keduanya hanya ada di
    baris furigana vektor kamishibai). Pola tata bahasa tidak berubah
    oleh filter ini di N4 (19 pola tetap); di N5 pola turun 53→49
    (〜なら 4→1, 〜つもり 2→1 — fragmen dari baris furigana). Skor
    naturalness tidak berubah (diukur di kamishibai + uji-ai
    sebelum/sesudah: naturalness 100/32 tetap).
    """
    tanpa_furigana = "\n".join(
        baris for baris in text.split("\n")
        if not _baris_furigana(baris))
    return re.sub(r"\s+", "", tanpa_furigana)


def _load_vocab_index():
    """Muat indeks gabungan sekali; kembalikan (kata_flag, semua_kata, maks).

    kata_flag: dict ekspresi -> (label_tersulit, "bluskyo N1, elzup N3").
    semua_kata: himpunan veto untuk penjaga tumpang-tindih — hanya
    ekspresi yang bisa di-flag (kata flag ∪ kata kurasi ∪ literal pola
    ∪ kata yang sudah dikenal). maks: panjang terpanjang di gabungan itu.
    Bila CSV hilang: ({}, set(), 0) + peringatan ke stderr.
    """
    global _vocab_index_cache
    if _vocab_index_cache is not None:
        return _vocab_index_cache
    path = _vocab_csv_path()
    if path is None:
        print("metrik.py: peringatan: data/vocab-combined-index.csv tidak "
              "ditemukan — deteksi kata hanya memakai daftar kurasi.",
              file=sys.stderr)
        _vocab_index_cache = ({}, set(), 0)
        return _vocab_index_cache
    pola_literal = set()
    for name in ("N4_PATTERNS", "N3PLUS_PATTERNS", "N2_PATTERNS",
                 "N1_PATTERNS", "ARCHAIC_PATTERNS"):
        for entri in globals().get(name, []):
            pola_literal.add(entri[0])
    kurasi = {entri[0] for entri in N3PLUS_WORDS}
    # Agregasi PER KATA (bukan per bacaan): satu kata bisa punya beberapa
    # baris (bacaan berbeda). Level digabung; bila SATU bacaan saja bilang
    # N5/N4 — atau satu bacaan saja ada di Minna — seluruh kata diveto.
    # (Tanpa ini, 日本 lolos lewat bacaan にっぽん padahal bacaan にほん
    # bertag kaiwa N5 + minna Bab 1.)
    per_kata = {}
    minna_kata = set()
    with open(path, encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            expr = (row.get("expression") or "").strip()
            if len(expr) < 2:
                continue
            if expr in kurasi or expr in pola_literal:
                continue
            if (row.get("minna_lesson") or "").strip():
                minna_kata.add(expr)
                continue
            levels = per_kata.setdefault(expr, {})
            for src, col in _CSV_WORD_SOURCES:
                for lv in (row.get(col) or "").split(";"):
                    lv = lv.strip()
                    if lv in _LEVEL_RANK:
                        levels.setdefault(src, set()).add(lv)
    flag = {}
    for expr, levels in per_kata.items():
        if expr in minna_kata:
            continue
        if len(levels) < 2:
            continue
        if not all(_LEVEL_RANK[lv] >= _LEVEL_RANK["N3"]
                   for lvset in levels.values() for lv in lvset):
            continue
        if expr in _CSV_WORD_SUBSTRING_DENYLIST:
            continue
        if expr in _CSV_WORD_SUFFIX_DENYLIST:
            continue
        tersulit = max(_LEVEL_RANK[lv]
                       for lvset in levels.values() for lv in lvset)
        per_sumber = ", ".join(
            f"{src} {sorted(lvset, key=_LEVEL_RANK.get, reverse=True)[0]}"
            for src, lvset in sorted(levels.items()))
        flag[expr] = (_RANK_LABEL[tersulit], per_sumber)
    # Penjaga tumpang-tindih HANYA memakai ekspresi yang bisa di-flag
    # (F-A-1): kata flag ∪ kata kurasi ∪ literal pola ∪ kata yang sudah
    # dikenal. Dulu himpunan ini adalah SEMUA baris CSV (13.107
    # ekspresi) tanpa filter — bentuk infleksi kata flag (応援します,
    # 応援する, 協力します) ikut mem-veto kata flag itu sendiri.
    # Supresi yang sah tetap bekerja karena pelakunya ada di sini:
    # 不可欠 / 実施する (kurasi — menekan 不可 / 施す), モンスター /
    # 考え直す / 考え込む (kata yang sudah dikenal — menekan スター /
    # 考え). Kata flag (のんびり / 引っ張る / 構える) tetap terdeteksi:
    # bentuk infleksinya tidak ada di himpunan veto, jadi tidak ada
    # yang mem-veto mereka.
    semua = set(flag) | kurasi | pola_literal | set(_CSV_WORD_KNOWN)
    maks = max((len(w) for w in semua), default=0)
    _vocab_index_cache = (flag, semua, maks)
    return _vocab_index_cache


def _csv_word_findings(text_flat):
    """Kembalikan [(jumlah, catatan)] kata di atas N4 dari indeks CSV."""
    flag, semua, maks = _load_vocab_index()
    if not flag:
        return []
    chars = set(text_flat)
    out = []
    for word, (label, per_sumber) in sorted(flag.items()):
        if word[0] not in chars:
            continue
        n = 0
        start = 0
        while True:
            i = text_flat.find(word, start)
            if i < 0:
                break
            start = i + 1
            end = i + len(word)
            # Penjaga tumpang-tindih: bila ada kata lain (kata flag,
            # kurasi, pola, atau kata yang sudah dikenal) yang
            # kemunculannya bertumpang-tindih dengan
            # rentang kata ini — mis. 施す di 実施する, さん di たくさん,
            # 日本 di 日本語, 不可 di 不可欠 — kata ini bukan kata yang
            # berdiri sendiri, lewati. Kata majemuk yang dimulai di awal
            # (決心 di 決心する) tidak kena, karena 決心する tidak ada di
            # indeks; kata yang sama persis di rentang yang tumpang-tindih
            # tidak membatalkan dirinya sendiri.
            if any(text_flat[j:j + L] in semua
                   and text_flat[j:j + L] != word
                   for j in range(max(0, i - maks + 1), end)
                   for L in range(len(word),
                                  min(maks, len(text_flat) - j) + 1)
                   if j + L > i and (j, L) != (i, len(word))):
                continue
            # Batang kata kerja: kata berakhiran kana baris-i/e yang
            # langsung diikuti ま/た/て/な/る/、/。/！/？/」/』/）/…
            # adalah batang (renyoukei), bukan kata mandiri.
            # Pengecualian: kata yang diawali お (bentuk sopan nomina,
            # mis. お願い) bukan batang — お + batang + 、 praktis
            # tidak ada (keigo memakai お + batang + になる/ください/
            # します, yang diikuti に/く/し, bukan pemisah). Tanpa ini,
            # お願い、 ikut tertekan padahal お願い nomina/interjeksi.
            # Pengecualian kedua (F-AF-1): kata non-verba yang diketahui
            # (ごめんなさい) tidak ditekan bila yang mengikutinya
            # pemisah kalimat — frasa itu bukan batang kata kerja.
            # Kelanjutan infleksi (ま/た/て/な/る) tetap menekan, sama
            # seperti sebelum perbaikan.
            if (word[-1] in _CSV_WORD_STEM_END and end < len(text_flat)
                    and text_flat[end] in _CSV_WORD_STEM_NEXT
                    and not (i > 0 and text_flat[i - 1] == "お")
                    and not (word in _CSV_WORD_STEM_SEPARATOR_EXEMPT
                             and text_flat[end] in _CSV_WORD_STEM_SEPARATORS)):
                continue
            n += 1
        if n:
            out.append((n, f"{label}: {word} [{per_sumber}]"))
    return out


def collect_findings(text_flat, level):
    """Kembalikan daftar (jumlah, catatan) temuan di atas level target,
    dalam urutan daftar kanonis (N4, N3PLUS, N2, N1, ARCHAIC),
    lalu regex, lalu kata N3+ kurasi + kata CSV dari indeks gabungan
    (hanya N5/N4; lihat _csv_word_findings).
    Satu fungsi untuk semua level — tidak ada cabang per-level.
    Entri yang muncul di beberapa daftar hanya dihitung sekali
    (salinan pertama dalam urutan kanonis yang dipakai catatannya)."""
    target = _LEVEL_RANK[level]
    seen = set()
    out = []
    for lst in (N4_PATTERNS, N3PLUS_PATTERNS, N2_PATTERNS,
                N1_PATTERNS, ARCHAIC_PATTERNS):
        for pat, note, guard in lst:
            if pat in seen:
                continue
            seen.add(pat)
            if _LEVEL_RANK.get(label_of(note), 0) > target:
                n = count_pattern(text_flat, pat, guard)
                if n:
                    out.append((n, note))
    out.extend(_regex_findings(text_flat, level))
    if level in ("N5", "N4"):
        out.extend(_collect_from_lists(text_flat, [N3PLUS_WORDS]))
        out.extend(_csv_word_findings(text_flat))
    return out


def detect_level(text_flat, level):
    """Cetak temuan di atas level target; kembalikan totalnya."""
    print(FINDINGS_HEADER[level])
    found = 0
    for n, note in collect_findings(text_flat, level):
        found += n
        print(f"  {n}x {note}")
    return found


def analyze(text, level):
    """Hitung semua metrik dan kembalikan sebagai dict (untuk MCP server
    dan alat lain). Tidak mencetak apa pun."""
    info = LEVEL_INFO[level]
    total_chars = len(text)
    kanji = len(KANJI_RE.findall(text))
    hiragana = len(HIRAGANA_RE.findall(text))
    katakana = len(KATAKANA_RE.findall(text))
    kana_kanji = kanji + hiragana + katakana
    kanji_ratio = (kanji / kana_kanji * 100) if kana_kanji else 0.0
    sentences = split_sentences(text)
    lengths = [len(s) for s in sentences]
    n_long = sum(1 for L in lengths if L > 60)
    n_short = sum(1 for L in lengths if L < 15)
    watashi = text.count("私は")
    watashi_per_1000 = (watashi / total_chars * 1000) if total_chars else 0.0
    paragraphs = [p for p in text.split("\n") if p.strip()]
    n_para = len(paragraphs) if paragraphs else 1
    conn_total = sum(text.count(c) for c in FORMAL_CONNECTORS)
    conn_per_para = conn_total / n_para
    final_counts = {p: len(re.findall(re.escape(p) + r"[。！？\s]", text)) for p in FINAL_PARTICLES}
    final_total = sum(final_counts.values())
    # Deteksi pola memakai teks tanpa spasi/baris baru, karena ekstraksi
    # PDF sering memotong pola di tengah baris (mis. "に決\nまってる").
    # _ratakan_teks juga membuang baris furigana (lihat F-A-4).
    text_flat = _ratakan_teks(text)
    findings = collect_findings(text_flat, level)
    total = sum(n for n, _ in findings)
    rm = rhythm_metrics(text)
    return {
        "level": level,
        "kanji_target": info["kanji"],
        "vocab_target": info["vocab"],
        "total_chars": total_chars,
        "sentences": len(sentences),
        "mean_length": mean(lengths),
        "sd_length": sd(lengths),
        "long_sentences": n_long,
        "long_pct": (n_long / len(sentences) * 100) if sentences else 0.0,
        "short_sentences": n_short,
        "short_pct": (n_short / len(sentences) * 100) if sentences else 0.0,
        "kanji": kanji,
        "kana_kanji": kana_kanji,
        "kanji_ratio": kanji_ratio,
        "watashi": watashi,
        "watashi_per_1000": watashi_per_1000,
        "connectors": conn_total,
        "connectors_per_para": conn_per_para,
        "final_particles": final_counts,
        "final_total": final_total,
        "rhythm_n_sentences": rm["n_sentences"],
        "sent_len_cv": rm["sent_len_cv"],
        "period_per_1k": rm["period_per_1k"],
        "comma_per_sent": rm["comma_per_sent"],
        "hiragana_ratio": rm["hiragana_ratio"],
        "findings": [{"count": n, "note": note} for n, note in findings],
        "total_findings": total,
    }


def main():
    ap = argparse.ArgumentParser(description="Pengukur gaya teks Jepang (jlpt).")
    ap.add_argument("--level", choices=["N5", "N4", "N3", "N2", "N1"],
                    default="N4", help="level target (default: N4)")
    ap.add_argument("path", help="berkas teks, atau - untuk stdin")
    args = ap.parse_args()
    level = args.level

    if args.path == "-":
        text = sys.stdin.read()
    else:
        try:
            with open(args.path, encoding="utf-8") as f:
                text = f.read()
        except FileNotFoundError:
            print(f"metrik.py: berkas tidak ditemukan: {args.path}", file=sys.stderr)
            sys.exit(1)
        except UnicodeDecodeError:
            print(f"metrik.py: berkas bukan teks UTF-8: {args.path}", file=sys.stderr)
            sys.exit(1)

    r = analyze(text, level)
    print(f"=== metrik.py (jlpt v2.0.1) — target: {level} "
          f"(kanji {r['kanji_target']}, kosakata {r['vocab_target']}) ===")
    print(f"karakter total: {r['total_chars']}")
    print(f"kalimat: {r['sentences']}")
    print(f"panjang kalimat rata-rata: {r['mean_length']:.1f} karakter")
    print(f"panjang kalimat simpangan baku: {r['sd_length']:.1f}")
    print(f"kalimat panjang (>60 karakter): {r['long_sentences']} ({r['long_pct']:.1f}%)")
    print(f"kalimat pendek (<15 karakter): {r['short_sentences']} ({r['short_pct']:.1f}%)")
    print(f"rasio kanji: {r['kanji_ratio']:.1f}% (kanji {r['kanji']} / kana+kanji {r['kana_kanji']})")
    print(f"私は: {r['watashi']} ({r['watashi_per_1000']:.2f} per 1000 karakter)")
    print(f"penghubung formal: {r['connectors']} ({r['connectors_per_para']:.2f} per paragraf)")
    print(f"partikel akhir kalimat (ね/よ/かな/さ/な): {r['final_total']} {r['final_particles']}")
    print()
    print("--- metrik ritme (yourbright: 1.105 manusia vs 1.105 Claude) ---")
    print(f"kalimat (untuk CV): {r['rhythm_n_sentences']}")
    print(f"sent_len_cv: {r['sent_len_cv']:.2f} (manusia 0,81 / AI 0,55; bagus >= 0,70)")
    print(f"period_per_1k: {r['period_per_1k']:.1f} (manusia 12,0 / AI 19,5; bagus <= 14)")
    print(f"comma_per_sent: {r['comma_per_sent']:.2f} (manusia 0,0 / AI 1,0; bagus = campuran, termasuk kalimat tanpa koma)")
    print(f"hiragana_ratio: {r['hiragana_ratio']:.2f} (manusia 0,30 / AI 0,48; bagus <= 0,42)")
    print()
    found = detect_level(_ratakan_teks(text), level)
    if not found:
        print("  (tidak ada)")
    print(f"total temuan di atas {level}: {found}")

    print("\nCatatan: semua angka di atas adalah diagnostik tanpa ambang lolos/gagal.")
    print("Keputusan akhir ada di tangan pembaca (lihat SKILL.md Langkah 5-6).")


if __name__ == "__main__":
    main()
