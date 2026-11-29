#!/usr/bin/env python3
"""
metrik.py - pengukur gaya teks bahasa Jepang untuk skill humanizer-jepang.

Versi 2.0.1 (skill 2.0.1, 29 November 2026).

Mengukur, tanpa ambang keras (diagnostik, bukan vonis):
  - pola N3+ yang terdeteksi (target: 0)
  - rasio kanji (karakter kanji / total karakter kana+kanji)
  - panjang kalimat: rata-rata, simpangan baku, % kalimat panjang (>60 karakter),
    % kalimat pendek (<15 karakter)
  - jumlah 私は per 1000 karakter
  - penghubung formal (さらに, そのため, したがって, つまり, また) per paragraf
  - partikel akhir kalimat (ね, よ, かな, さ, な)
  - 4 metrik ritme yourbright (sent_len_cv, period_per_1k,
    comma_per_sent, hiragana_ratio) — dilaporkan selalu; hanya CV yang
    bisa jadi temuan P1 (bila CV < 0,70 pada >= 10 kalimat)
  - temuan naturalness: 44 ID taksonomi (23 geonwoo + 21 cross-check
    v2.0.1) + tell-word hanya-flag (地味/けれど — dilaporkan, tidak
    dihitung, tidak memengaruhi skor)

Semua angka adalah diagnostik. Tidak ada ambang lolos/gagal: kalibrasi ambang
dari teks pembelajar N4 sungguhan adalah pekerjaan
lanjutan. Sampai ada korpus itu, skrip hanya melaporkan angka dan temuan,
dan keputusan akhir ada di tangan pembaca.

Pakai:
    python3 metrik.py berkas.txt
    cat teks.txt | python3 metrik.py -
"""

import argparse
import csv
import math
import os
import re
import sys


def _prev(text, start, n=1):
    return text[start - n:start] if start >= n else ""


def _next(text, end, n=1):
    return text[end:end + n]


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
    return _next(text, end) == "い"


def guard_beshi(text, start, end):
    # Artefak ekstraksi: "すべて失敗" yang terpotong furigananya
    # menjadi "すべしっぱい" mengandung "べし" — bukan 〜べし (kuno).
    # Bentuk 〜べし yang asli tidak pernah diikuti っ.
    return _next(text, end) == "っ"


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

def guard_maji(text, start, end):
    # "真面目" (まじめ) dan "まじない" (mantra) mengandung "まじ" —
    # bukan 〜まじ (kuno).
    return _next(text, end) in ("め", "な")

def guard_zaru(text, start, end):
    # "ざるを得ない" / "ざるをえない" adalah pola N2. Yang ditandai di
    # sini hanya "ざる" telanjang (kuno).
    nxt = _next(text, end, 3)
    return nxt.startswith("を得") or nxt.startswith("をえ")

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

# Pola tata bahasa N3 ke atas (dari references/jlpt-n3plus-flags.md).
# Ditulis sebagai potongan string yang dicari apa adanya; pola yang
# butuh bentuk kata kerja ditulis sebagai regex.
N3PLUS_PATTERNS = [
    # Putusan bundle (lihat ../jlpt/references/level-per-source.md):
    # 〜ざるを得ない N2 (Bunpro 397; jpnotes pelajaran 44 menaruhnya
    # di N3 — sumber berbeda).
    ("ざるを得ない", "N2: 〜ざるを得ない -> 〜なければならない", None),
    ("ざるを得ません", "N2: 〜ざるを得ません (bentuk sopan) -> 〜なければなりません", None),
    ("ざるをえません", "N2: 〜ざるをえません (bentuk sopan) -> 〜なければなりません", None),
    # Putusan final: 〜かねる N2 (Bunpro). Jangan dikacaukan dengan
    # 〜かねない ("bisa jadi buruk") — artinya berlawanan.
    ("かねる", "N2: 〜かねる (tidak bisa) -> 〜できない / 〜にくい", None),
    ("かねません", "N2: 〜かねません (bentuk sopan) -> 〜できません — bisa juga 〜かねない (bisa jadi buruk, N2), bedakan dari konteks", None),
    # Putusan final: 〜ものだ N3 (Bunpro 223; JLPTsensei N3). Bentuk pola
    # yang ditandai: ものだ / ものです / もんだ / たものだ (たものだ
    # tercakup lewat potongan "ものだ"). Nomina biasa (食べるもの) TIDAK
    # ditandai: tidak ada entri "もの" telanjang, guard_monoda
    # mengecualikan 本物だ, guard_monda mengecualikan 問題 (もんだい).
    ("ものだ", "N3: 〜ものだ -> 〜のだ / kalimat biasa", guard_monoda),
    ("ものです", "N3: 〜ものです -> 〜のです / kalimat biasa", None),
    ("もんだ", "N3: 〜もんだ -> 〜のだ / kalimat biasa", guard_monda),
    ("ものではない", "N2: 〜ものではない -> 〜ないほうがいい", None),
    ("わけだ", "N3: 〜わけだ -> 〜のだ", None),
    ("おかげで", "N3: 〜おかげで -> 〜から", None),
    ("に違いない", "N3: 〜に違いない -> 〜はずだ / 〜と思う", None),
    # Putusan final: N2 (Bunpro + JLPTsensei sepakat N2; jpnotes pelajaran
    # 57 menaruhnya di N3 — sumber berbeda).
    ("てたまらない", "N2: 〜てたまらない -> とても + predikat aslinya (暑くてたまらない -> とても暑い; 会いたくてたまらない -> とても会いたい)", None),
    ("てしょうがない", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", None),
    ("てしょうが", "N2: 〜てしょうがない -> とても + predikat aslinya (暑くてしょうがない -> とても暑い; 会いたくてしょうがない -> とても会いたい)", guard_te_shikata),
    ("てしかたがない", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", None),
    ("てしかたが", "N2: 〜てしかたがない -> とても + predikat aslinya (暑くてしかたがない -> とても暑い; 会いたくてしかたがない -> とても会いたい)", guard_te_shikata),
    # Putusan final: N3 (Bunpro 315; jpnotes pelajaran 53).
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
    # Putusan final: N1 (Bunpro 864).
    ("や否や", "N1: 〜や否や -> 〜とすぐに", None),
    # 〜べし: N1 (edewakaru dan elon.io menaruhnya N1; Bunpro tidak ditemukan
    # setelah 2 percobaan pencarian tajam, 29 Nov 2026 — lihat
    # ../jlpt/references/level-per-source.md).
    ("べし", "N1: 〜べし -> 〜べきだ / 〜しなければならない", guard_beshi),
    # 〜ねばならない: N2 (hanabira N2; indeks grammar baris 644) —
    # putusan V2 ronde 3: dipindah dari N1 ke N2. Ada juga di
    # N2_PATTERNS jlpt; entri di sini supaya terdeteksi di target N4/N5.
    ("ねばならない", "N2: 〜ねばならない -> 〜しなければならない", None),
    # Putusan final: N2 (Bunpro 690; jpnotes pelajaran 67 N2).
    ("をめぐって", "N2: 〜をめぐって -> 〜について", None),
    ("にわたって", "N2: 〜にわたって -> 〜のあいだ", None),
    # 〜に伴って: N3 (jpnotes N3; indeks grammar baris 596) — padanan
    # 〜につれて (N3), bukan 〜ながら.
    ("に伴って", "N3: 〜に伴って -> 〜につれて", None),
    # Putusan final: さえ N3 (Bunpro). 〜さえ〜ば dicocokkan DULU lewat
    # regex (N3PLUS_REGEX) supaya penjelasannya benar; guard_sae mencegah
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
    # judul halaman "べき (JLPT N3) | Bunpro"); jpnotes pelajaran 56 N3.
    ("べき", "N3: 〜べきだ -> 〜ほうがいい / 〜なければならない", None),
    ("に決まって", "N3: 〜に決まっている -> 〜はずだ / きっと〜", None),
    # Putusan final: 〜させん adalah ん-negation = "lisan/slang, di luar
    # JLPT" (Bunpro ん Slang N0) — bukan bentuk kuno. Bentuk ぬ klasik
    # (させぬ) adalah N2. Bentuk ねえ-contraction (逃がさねえ) dicocokkan
    # lewat regex (N3PLUS_REGEX).
    ("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation, mis. 逃がさん) -> 〜させない", None),
    ("させぬ", "N2: 〜させぬ (bentuk ぬ klasik) -> 〜させない", None),
    # よくも DIHAPUS dari detektor (putusan final): itu kosakata/adverbia
    # (Bunpro vocab 善くも), bukan pola tata bahasa. Disebut di SKILL.md
    # sebagai kosakata, tidak dideteksi.
    ("ずに", "N3: 〜ずに -> 〜ません", None),
    ("にかけて", "N3: 〜にかけて -> 〜のあいだ", None),
    ("せいか", "N3: 〜せいか -> 〜からかもしれない", None),
    ("にあたって", "N2: 〜にあたって -> 〜ときに", None),
    ("に先立って", "N2: 〜に先立って -> 〜前に", None),
]

# Pola regex (bentuk kata kerja yang berubah-ubah, tidak bisa dicari
# sebagai potongan tetap).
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

ARCHAIC_PATTERNS = [
    # Putusan final: 〜させん dan 〜さねえ adalah "lisan/slang, di luar
    # JLPT" (Bunpro ん Slang N0) — bukan kuno — tetapi tetap ditandai di
    # target N1 karena di luar JLPT.
    ("させん", "lisan/slang, di luar JLPT: 〜させん (ん-negation) -> 〜させない", None),
    ("さねえ", "lisan/slang, di luar JLPT: 〜さねえ (ねえ-contraction, mis. 逃がさねえ) -> 〜さない", None),
    ("ざる", "kuno: 〜ざる -> 〜ない", guard_zaru),
    ("まじ", "kuno: 〜まじ -> 〜ないだろう", guard_maji),
]

N3PLUS_REGEX = [
    # Bentuk volitional + と + kata kerja (〜ようとする, N3 — Bunpro 267,
    # JLPTsensei N3, jpnotes pelajaran 44). Bukan 〜ようと思う (N4) atau 〜ようと考える —
    # lookahead mengecualikan 思/考. Varian volitional + と + kata kerja lain
    # (強くなろうと努力した, tanpa する) ikut terdeteksi — varian ini
    # belum terverifikasi (lihat ../jlpt/references/level-per-source.md).
    (r"[おこそとのほもよろごぞどぼぽ]うと(?![思考])", "N3: 〜ようとする -> 〜てみる / 〜する"),
    # 〜さえ〜ば (N3): dicocokkan dulu supaya penjelasannya benar — lihat
    # guard_sae pada entri "さえ" di atas.
    (r"さえ[ぁ-ん]{1,12}ば", "N3: 〜さえ〜ば -> 〜も〜ば"),
    # 〜ねえ contraction (lisan/slang, di luar JLPT): bentuk-ない yang
    # berkontraksi menjadi ねえ (mis. 逃がさねえ). Kelas huruf di depan
    # ねえ dibatasi akhiran batang-ない (baris-a) supaya interjeksi "ねえ"
    # tidak ikut terdeteksi.
    (r"[かさたなはまやらわがざだばぱ]ねえ", "lisan/slang, di luar JLPT: 〜ねえ (mis. 逃がさねえ) -> 〜ない"),
]

# Kosakata di atas N4 (dari references/jlpt-n3plus-flags.md).
N3PLUS_WORDS = [
    ("曖昧", "N3: 曖昧 -> はっきりしない"),
    ("妥協", "N3: 妥協 -> ゆずる / がまんする"),
    ("矛盾", "N3: 矛盾 -> 合わない"),
    ("獲得", "N3: 獲得する -> 手に入れる / もらう"),
    ("実施", "N3: 実施する -> 行う / する"),
    ("重要", "N3: 重要 -> 大切"),
    ("不可欠", "N3: 不可欠 -> 大切 / 必要"),
    ("検討", "N3: 検討する -> 考える"),
    ("改善", "N3: 改善する -> よくする"),
    ("非常", "N3: 非常 -> とても"),
    ("確実", "N3: 確実 -> たしか / きっと"),
    ("恐らく", "N3: 恐らく -> たぶん"),
    ("既に", "N3: 既に -> もう"),
    ("直ちに", "N3: 直ちに -> すぐに"),
    ("徐々に", "N3: 徐々に -> 少しずつ"),
    ("益々", "N3: 益々 -> もっと"),
    ("依然", "N3: 依然 -> まだ"),
    ("敢えて", "N3: 敢えて -> わざわざ"),
    ("故に", "N3: 故に -> だから"),
    ("因みに", "N3: 因みに -> ところで"),
    ("殆ど", "kanji: 殆ど -> ほとんど (hiragana)"),
    ("是非", "kanji: 是非 -> ぜひ (hiragana)"),
    ("沢山", "kanji: 沢山 -> たくさん (hiragana)"),
    ("勿論", "kanji: 勿論 -> もちろん (hiragana)"),
    ("多分", "kanji: 多分 -> たぶん (hiragana)"),
]

FORMAL_CONNECTORS = ["さらに", "そのため", "したがって", "つまり", "また"]
FINAL_PARTICLES = ["ね", "よ", "かな", "さ", "な"]

# ---------------------------------------------------------------------------
# Temuan naturalness (di luar level) — adopsi dari geonwoo-jeong/
# japanese-humanizer (MIT; salinan mentah di
# ~/workspace/jlpt-scrape-full/geonwoo-japanese-humanizer/, atribusi di
# references/sources.md) + v2.0.1: 21 ID baru dari cross-check 3 repo
# humanizer (tqkqt0/humanizer-jp, gonta223/humanizer-ja,
# yourbright-jp/humanizer-jp — atribusi di references/sources.md bagian 3).
# Idenya diambil dari scripts/
# profile-japanese-text.mjs di repo itu — DIBACA saja, tidak dijalankan,
# tidak diinstal — lalu ditulis ulang sebagai pencocokan string/regex
# Python di bawah ini. ID taksonomi (JA-TL-05 dst.) sama persis dengan
# yang didefinisikan di references/ai-tells-jepang.md bagian F.
#
# Ini TAMBAHAN diagnostik: tidak mengubah satu pun metrik level di atas.
# Setiap temuan membawa prioritas P1/P2/P3 (bobot 4/3/1) dan
# rewrite_priority_score = min(100, 8 * jumlah bobot) — ukuran beban
# kerja, bukan vonis. Ambang action_level mengikuti repo asal:
# 0 = none, 1-34 = light_pass, 35-69 = standard_pass, 70-100 = full_pass.
# Keterbatasan: tidak ada protected-span masking seperti skrip asal
# (kutipan 「...」 ikut dipindai) dan tidak ada analisis morfologi —
# semua pola di bawah adalah pencocokan permukaan; P2/P3 wajib dicek
# konteksnya sebelum diubah (lihat SKILL.md, urutan perbaikan).
# ---------------------------------------------------------------------------

# (id, prioritas, bobot, label, regex) — satu temuan per kemunculan.
NATURALNESS_REGEX = [
    ("JA-TL-05", "P1", 4, "冗長な可能表現 〜することができる",
     r"[^\s。！？、,]{2,}ことが(?:でき(?:る|ます)|可能(?:です|である)?)"),
    ("JA-TL-04", "P1", 4, "サ変名詞 + を行う/実施する/実行する",
     r"[一-龠々ぁ-んァ-ンー]{2,}を(?:行う|行います|実施する|実施します|実行する|実行します)"),
    ("JA-TL-03", "P2", 3, "受動態 + によって/により",
     r"(?:によって|により).{0,20}?(?:された|される|されました|行われた|行われます|実施された|決定された)"),
    ("JA-WR-08", "P1", 4, "「の」連続",
     r"(?:[^。！？、,\s]{1,12}の){3,}[^。！？、,\s]{1,12}"),
    ("JA-RB-19", "P1", 4, "二重否定",
     r"ないわけではない|ないとはいえない|なくもない|この目標を達成するために|現時点においては"),
    ("JA-AI-14", "P2", 3, "締め定型",
     # v2.0.1 — perluasan JA-AI-14 (tqkqt0 §6 "課題と今後の展望" +
     # §25 kesimpulan positif kosong; gonta223 No. 2 "今後の展開が注目されます"
     # + 〜と言えるでしょう): penutup template + kesimpulan kosong.
     r"このように.*(?:重要です|重要である|不可欠です)|今後も注目され|今後の展開が注目され|課題と今後の展望|といえ(?:ます|るでしょう|よう)"),
    # --- v2.0.1: 21 ID baru dari cross-check 3 repo humanizer (tqkqt0,
    # gonta223, yourbright) — lihat references/ai-tells-jepang.md bagian F.
    # Definisi + prioritas tiap ID ada di sana; di sini hanya deteksinya.
    ("JA-TL-24", "P2", 3, "出典が曖昧",
     r"専門家は指摘しています|専門家によると|と言われています|調査結果が示すように|調査によると|多くの企業が|業界関係者によると|一般的に言われています"),
    ("JA-AI-25", "P2", 3, "事実 + 意義の付言",
     r"を示しており|を示しています|を物語っています|を浮き彫りにしており"),
    ("JA-TL-26", "P2", 3, "コピュラ回避",
     r"となっています|という役割を果たしています|を有しています|が挙げられます|が可能となっています"),
    ("JA-AI-30", "P1", 4, "チャット表現",
     r"お役に立てば幸いです|もちろんです|承知しました|おっしゃる通りです|しましょうか|以下に示します|ぜひお試しください"),
    ("JA-AI-31", "P2", 3, "知識カットオフの言い訳",
     r"私の知識の範囲では|詳細は明らかにされていません|表舞台には出ていない|と推測されます"),
    # おっしゃる通りです sudah ditandai JA-AI-30 (P1) — entri ini hanya
    # menangkap bentuk telanjang (おっしゃる通り。) supaya tidak ganda.
    ("JA-AI-32", "P2", 3, "追従的な口調",
     r"素晴らしいご質問ですね|非常に良い指摘です|おっしゃる通り(?!です)"),
    ("JA-AI-34", "P2", 3, "疑似深遠な表現",
     r"本質的には|突き詰めると|要するに|真に問われているのは|根本的な問題は|そもそも論として"),
    # Tell-word yourbright (整理する/しておきたい) dipetakan ke JA-AI-34:
    # frasa wacana formulaik yang terdengar rapi tanpa menambah isi.
    ("JA-AI-34", "P2", 3, "tell-word 整理する/しておきたい",
     r"整理(?:する|すると|して)|してお(?:き|こ)(?:たい|ます|う)"),
    ("JA-AI-35", "P2", 3, "テンプレート冒頭/前置きナレーション",
     r"(?:本記事|この記事)で(?:は|も)|まずは[^。]{0,30}から見ていきましょう|順に整理していきます|急速に進展しており|急速に進展しています|が注目を集めています"),
    ("JA-AI-38", "P2", 3, "会話的な入り",
     r"正直に言うと|ぶっちゃけ|実のところ|ここだけの話|率直に言えば"),
    ("JA-AI-40", "P2", 3, "説教的な前置き",
     r"ここで重要なのは|について理解しておく必要があります|注意すべき点として"),
    # ♪/♫ (U+266A/U+266B) DIKECUALIKAN dari rentang Dingbats: itu penanda
    # nyanyian/bunyi di naskah (stage direction), bukan emoji.
    ("JA-AI-43", "P2", 3, "絵文字",
     r"[\U0001F300-\U0001FAFF\u2600-\u2669\u266C-\u27BF\u2B00-\u2BFF]"),
]

# JA-TL-33 / JA-AI-27 / JA-AI-39 / JA-WR-44 butuh logika kalimat, bukan
# satu regex — lihat collect_naturalness() di bawah.

NATURALNESS_CONNECTORS = ["まず", "さらに", "また", "一方で", "このように",
                          "したがって", "そのため", "つまり", "なお", "加えて"]
NATURALNESS_ABSTRACT = ["重要", "効果的", "包括的", "体系的", "可能性",
                        "不可欠", "持続可能", "促進", "活用", "最適化",
                        # v2.0.1 — perluasan JA-AI-12 (tqkqt0 §2/§38,
                        # gonta223 No. 2, yourbright §5): kata evaluasi
                        # tetap + frasa tell-word + kata ketenaran/media
                        # (§2: 各種メディアで取り上げられ, 大手メディアが報道,
                        # 著名な専門家による, SNSでも大きな話題に, フォロワー数).
                        # "高い水準で実現されている" TIDAK ditulis terpisah:
                        # sudah tercakup "高い水準" (satu kemunculan dihitung
                        # sekali, bukan dua kali). Tiga entri ditulis bentuk
                        # awalan (〜して/〜与え/〜求められ) supaya bentuk biasa
                        # dan bentuk sopan sama-sama tertangkap.
                        "浮き彫りにして", "多面的な", "画期的な",
                        "注目に値する", "重要な示唆を与え",
                        "が求められ", "高い水準", "誇る", "豊かな",
                        "各種メディアで取り上げられ", "大手メディアが報道",
                        "著名な専門家による", r"SNS\s*でも大きな話題に",
                        "フォロワー数",
                        "心に響く", "圧巻の", "ではないでしょうか"]
NATURALNESS_LOANWORDS = ["アジェンダ", "インキュベーション", "インタラクティブ",
                         "ソリューション", "イノベーション", "エンゲージメント",
                         "コミットメント", "シナジー"]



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


def _regex_findings(text_flat):
    """Temuan regex (〜ようとする, 〜さえ〜ば, 〜ねえ-contraction).
    Skill ini N4-locked: 〜ようとする / 〜さえ〜ば (N3) selalu dibaca.
    Kecocokan "さねえ" dilewati di sini karena entri literal さねえ
    (ARCHAIC_PATTERNS) sudah menghitungnya (tanpa skip ini, さねえ
    terhitung 2x)."""
    out = []
    for pat, note in N3PLUS_REGEX:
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
            if label_of(note) == "slang" and m.group() == "さねえ":
                continue
            hits.append(m.group())
        if hits:
            out.append((len(hits), note))
    return out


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


def collect_findings(text, text_flat):
    """Kembalikan daftar (jumlah, catatan) temuan di atas N4.
    Routing V1 (ronde 3): satu fungsi kumulatif, table-driven —
    level tiap entri dibaca dari awalan catatannya, dan sebuah entri
    ditandai kalau levelnya DI ATAS N4. Dulu main() hanya membaca
    N3PLUS_PATTERNS, sehingga 32 pola N2/N1 yang tidak ada di N3PLUS
    tidak pernah ter-flag (bug A). Entri yang muncul di beberapa
    daftar hanya dihitung sekali. Kata kurasi N3+ dihitung pada teks asli
    (seperti sebelumnya), bukan teks tanpa spasi; kata CSV dihitung pada
    teks tanpa spasi — lihat _csv_word_findings."""
    target = _LEVEL_RANK["N4"]
    seen = set()
    out = []
    for lst in (N3PLUS_PATTERNS, N2_PATTERNS, N1_PATTERNS, ARCHAIC_PATTERNS):
        for pat, note, guard in lst:
            if pat in seen:
                continue
            seen.add(pat)
            if _LEVEL_RANK.get(label_of(note), 0) > target:
                n = count_pattern(text_flat, pat, guard)
                if n:
                    out.append((n, note))
    out.extend(_regex_findings(text_flat))
    for word, note in N3PLUS_WORDS:
        n = text.count(word)
        if n:
            out.append((n, note))
    out.extend(_csv_word_findings(text_flat))
    return out


def collect_naturalness(text, text_flat):
    """Kembalikan (temuan, skor, action_level, flag_hanya). Temuan: daftar
    (jumlah, bobot, catatan). Skor memakai bobot tiap kemunculan:
    rewrite_priority_score = min(100, 8 * jumlah bobot) — bobot P1=4,
    P2=3, P3=1; ambang 0 = none, 1-34 = light_pass, 35-69 =
    standard_pass, 70-100 = full_pass. flag_hanya: daftar (jumlah,
    catatan) tell-word yang HANYA di-flag (tidak dihitung sebagai temuan,
    tidak memengaruhi skor, tidak boleh memicu tulis ulang otomatis)."""
    out = []
    flags = []

    def add(n, weight, note):
        if n:
            out.append((n, weight, note))

    for tid, pri, weight, label, pat in NATURALNESS_REGEX:
        n = len(re.findall(pat, text_flat))
        add(n, weight, f"[{pri} {tid}] {label}")
    # JA-AI-11 (P2): konektor formulaik — satu temuan kalau ada yang
    # berulang (>=2x) atau totalnya >=5. Detail memuat juga hitungan
    # 一方/つまり di awal kalimat (tell-word yourbright).
    conn_counts = {w: text_flat.count(w) for w in NATURALNESS_CONNECTORS}
    conn_total = sum(conn_counts.values())
    if any(c >= 2 for c in conn_counts.values()) or conn_total >= 5:
        detail = ", ".join(f"{w}:{c}" for w, c in conn_counts.items() if c)
        sent_start = len(re.findall(r"(?:^|[。！？\n])\s*(?:一方|つまり)", text))
        if sent_start:
            detail += f"; awal kalimat 一方/つまり {sent_start}x"
        add(1, 3, f"[P2 JA-AI-11] konektor formulaik berulang/total {conn_total} ({detail})")
    # JA-WR-21 (P1): 敬体/常体 campur — masing-masing >=2 akhir kalimat.
    polite = len(re.findall(r"(?:です|ます|ました|でした|ません|ください)[。！？]", text_flat))
    # (?<![まで]) supaya "した" di dalam "ました"/"でした" tidak ikut
    # terhitung 常体 — keduanya bentuk sopan.
    plain = len(re.findall(r"(?<![まで])(?:だ|である|する|した|なる|なった)[。！？]", text_flat))
    if polite >= 2 and plain >= 2:
        add(1, 4, f"[P1 JA-WR-21] 文体混在: 敬体 {polite}x / 常体 {plain}x akhir kalimat")
    # JA-AI-12 (P3): kepadatan kata abstrak — satu temuan kalau total >=5.
    # (重要/不可欠 juga sudah ditandai sebagai kata N3 di atas; ini metrik
    # kepadatan, bukan per kata.)
    abs_counts = {w: text_flat.count(w) for w in NATURALNESS_ABSTRACT}
    abs_total = sum(abs_counts.values())
    if abs_total >= 5:
        detail = ", ".join(f"{w}:{c}" for w, c in abs_counts.items() if c)
        add(1, 1, f"[P3 JA-AI-12] kata abstrak/total {abs_total} ({detail})")
    # JA-TL-06 (P3): kata serapan belum定着 — satu temuan per kata yang >=2x.
    for w in NATURALNESS_LOANWORDS:
        c = text_flat.count(w)
        add(1 if c >= 2 else 0, 1, f"[P3 JA-TL-06] kata serapan {w}:{c}")
    # JA-WR-09 (P1): kalimat >100 karakter atau koma >=4 — dihitung pada
    # teks tanpa spasi, supaya ekstraksi furigana ber-spasi (mis.
    # kamishibai-kanji.txt) tidak menggembungkan panjang kalimat.
    flat_sentences = [s for s in re.split(r"[。！？]+", text_flat) if s]
    n_wr09 = sum(1 for s in flat_sentences if len(s) > 100 or s.count("、") >= 4)
    add(n_wr09, 4, "[P1 JA-WR-09] kalimat >100 karakter atau koma >=4")
    # JA-TL-33 (P1): カタカナ・カタカナ (中黒による複合語). Hanya katakana:
    # daftar paralel kanji (赤・青・黄) dan pemisah nama kanji (田中・佐藤)
    # tidak ikut. Guard: lewati bila diikuti ： atau : — itu label
    # pembicara naskah ("ハガネ・テツ："), bukan senyawa. Batasan sisa:
    # daftar paralel katakana (リンゴ・ミカン) dan pemisah nama katakana
    # di prosa (ジョン・スミスは…) ikut terdeteksi — cek konteks.
    n33 = 0
    for m in re.finditer(r"[ァ-ンー]+・[ァ-ンー]+", text_flat):
        nxt = text_flat[m.end():m.end() + 1]
        if nxt in ("：", ":"):
            continue
        n33 += 1
    add(n33, 4, "[P1 JA-TL-33] 中黒によるカタカナ複合語")
    # JA-AI-27 (P2): paralelisme negatif — pasangan kalimat
    # "〜ではない。〜だ。" atau "〜だけでなく" dipakai >= 2x.
    r_sent = rhythm_sentences(text)
    n_neg = 0
    for a, b in zip(r_sent, r_sent[1:]):
        a_end = a.strip().rstrip("。！？")
        b_end = b.strip().rstrip("。！？")
        if a_end.endswith("ではない") and b_end.endswith("だ"):
            n_neg += 1
    if text_flat.count("だけでなく") >= 2:
        n_neg += 1
    add(n_neg, 3, "[P2 JA-AI-27] paralelisme negatif (〜ではない。〜だ。/〜だけでなく berulang)")
    # JA-AI-39 (P2): 体言止め 3+ kalimat berurutan — 1 temuan per rangkaian.
    # 1-2 kalimat per paragraf BOLEH (malah dianjurkan yourbright untuk ritme).
    n_runs = 0
    run = 0
    for s in r_sent:
        if _is_taigen_dome(s):
            run += 1
        else:
            if run >= 3:
                n_runs += 1
            run = 0
    if run >= 3:
        n_runs += 1
    add(n_runs, 3, "[P2 JA-AI-39] 体言止め 3+ kalimat berurutan")
    # Metrik ritme CV (yourbright, temuan JA-CV): P1 bila CV < 0,70 DAN
    # kalimat >= 10. Alasan ambang kalimat ada di rhythm_metrics — di
    # bawah 10 kalimat CV hanya dilaporkan, tidak jadi temuan.
    rm = rhythm_metrics(text)
    if rm["n_sentences"] >= 10 and rm["sent_len_cv"] < 0.70:
        add(1, 4, f"[P1 JA-CV] ritme kalimat seragam (CV {rm['sent_len_cv']:.2f} < 0,70 pada {rm['n_sentences']} kalimat)")
    # JA-WR-44 (P2): inkonsistensi tanda baca — HANYA bila ada tell lain
    # (tqkqt0 sendiri memperingatkan: sendirian bukan bukti). Dicek paling
    # akhir supaya "tell lain" sudah terhitung.
    has_curly = ("“" in text or "”" in text)
    has_kagikakko = ("「" in text or "」" in text)
    has_half = ("(" in text or ")" in text or "[" in text or "]" in text)
    has_full = ("（" in text or "）" in text or "［" in text or "］" in text)
    if ((has_curly and has_kagikakko) or (has_half and has_full)) and out:
        add(1, 3, "[P2 JA-WR-44] tanda baca tidak konsisten (campur 「」/“” atau ()/（）) — hanya dihitung bersama tell lain")
    # Tell-word hanya-flag (yourbright): 地味 / けれど — dilaporkan,
    # tidak dihitung sebagai temuan, tidak memengaruhi skor, dan tidak
    # boleh memicu tulis ulang otomatis.
    for word, tid in (("地味", "JA-AI-12"), ("けれど", "JA-AI-11")):
        c = text_flat.count(word)
        if c:
            flags.append((c, f"[flag {tid}] tell-word {word}:{c} (hanya flag — jangan tulis ulang otomatis)"))

    raw = sum(weight * n for n, weight, _ in out)
    score = min(100, raw * 8)
    level = ("none" if score == 0 else "light_pass" if score < 35
             else "standard_pass" if score < 70 else "full_pass")
    return out, score, level, flags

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
    """Kalimat untuk metrik ritme (yourbright humanize_check.py):
    buang blok kode + marka markdown, pecah di 。！？, simpan yang
    >= 2 karakter. TIDAK pecah di baris baru — ekstraksi furigana
    ber-spasi (mis. kamishibai-kanji.txt) memotong kalimat di tengah
    baris, jadi baris baru bukan batas kalimat di sini."""
    t = re.sub(r"```.*?```", "", text, flags=re.S)
    t = re.sub(r"`[^`]*`", "", t)
    t = re.sub(r"^#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"[*_>|]", "", t)
    parts = re.split(r"(?<=[。！？])", t)
    return [s.strip() for s in parts if len(s.strip()) >= 2]


def rhythm_metrics(text):
    """4 metrik yourbright (1.105 artikel manusia vs 1.105 artikel Claude,
    topik sama; lihat references/ai-tells-jepang.md bagian F5).
    Dikembalikan SELALU sebagai diagnostik — hanya CV yang bisa jadi
    temuan (di collect_naturalness), dan hanya bila kalimat >= 10:
    benchmark yourbright adalah ARTIKEL; di bawah 10 kalimat CV tidak
    stabil (satu kalimat mengubahnya > 0,1) dan teks pembelajar N4 memang
    pendek-seragam (teks uji-n4 yang bersih pun CV-nya 0,39 pada 6
    kalimat — menandainya akan menghancurkan invarian "teks bersih = 0").
    Di bawah 3 kalimat CV dilaporkan 0,00 (skrip asal menolak mendiagnosis
    di bawah 3 kalimat). Ketiga metrik lain TIDAK PERNAH jadi temuan:
    period_per_1k dan hiragana_ratio pada teks pembelajar N4 memang jauh
    dari benchmark artikel (kalimat pendek -> period padat; kanji
    dibatasi N5+N4 -> hiragana tinggi) — itu ciri level, bukan tell AI.
    Fungsi ini dipakai juga oleh jlpt/scripts/metrik.py dan MCP analyze
    (cermin): ketiganya harus memberi angka yang sama pada teks yang sama.
    """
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


def _is_taigen_dome(sentence):
    """Kalimat berakhiran nomina (体言止め): huruf terakhir kanji atau
    katakana. Kalimat berakhiran kata kerja/kopula (hiragana: です/ます/
    だ/する/した/なる dst.) BUKAN taigen-dome. Batasan: akhiran nomina
    hiragana (jarang di prosa) tidak terdeteksi."""
    s = sentence.strip().rstrip("。！？ \n")
    if not s:
        return False
    last = s[-1]
    return bool(KANJI_RE.match(last) or KATAKANA_RE.match(last))


def main():
    ap = argparse.ArgumentParser(description="Pengukur gaya teks Jepang (humanizer-jepang).")
    ap.add_argument("path", help="berkas teks, atau - untuk stdin")
    args = ap.parse_args()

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

    print("=== metrik.py (humanizer-jepang v2.0.1) ===")
    print(f"karakter total: {total_chars}")
    print(f"kalimat: {len(sentences)}")
    print(f"panjang kalimat rata-rata: {mean(lengths):.1f} karakter")
    print(f"panjang kalimat simpangan baku: {sd(lengths):.1f}")
    print(f"kalimat panjang (>60 karakter): {n_long} ({n_long / len(sentences) * 100 if sentences else 0:.1f}%)")
    print(f"kalimat pendek (<15 karakter): {n_short} ({n_short / len(sentences) * 100 if sentences else 0:.1f}%)")
    print(f"rasio kanji: {kanji_ratio:.1f}% (kanji {kanji} / kana+kanji {kana_kanji})")
    print(f"私は: {watashi} ({watashi_per_1000:.2f} per 1000 karakter)")
    print(f"penghubung formal: {conn_total} ({conn_per_para:.2f} per paragraf)")
    print(f"partikel akhir kalimat (ね/よ/かな/さ/な): {final_total} {final_counts}")

    print("\n--- metrik ritme (yourbright: 1.105 manusia vs 1.105 Claude) ---")
    rm = rhythm_metrics(text)
    print(f"kalimat (untuk CV): {rm['n_sentences']}")
    print(f"sent_len_cv: {rm['sent_len_cv']:.2f} (manusia 0,81 / AI 0,55; bagus >= 0,70)")
    print(f"period_per_1k: {rm['period_per_1k']:.1f} (manusia 12,0 / AI 19,5; bagus <= 14)")
    print(f"comma_per_sent: {rm['comma_per_sent']:.2f} (manusia 0,0 / AI 1,0; bagus = campuran, termasuk kalimat tanpa koma)")
    print(f"hiragana_ratio: {rm['hiragana_ratio']:.2f} (manusia 0,30 / AI 0,48; bagus <= 0,42)")

    print("\n--- pola N3+ terdeteksi (target: 0) ---")
    # Deteksi pola memakai teks tanpa spasi/baris baru, karena ekstraksi
    # PDF sering memotong pola di tengah baris (mis. "に決\nまってる").
    # _ratakan_teks juga membuang baris furigana (lihat F-A-4).
    text_flat = _ratakan_teks(text)
    found = 0
    for n, note in collect_findings(text, text_flat):
        found += n
        print(f"  {n}x {note}")
    if not found:
        print("  (tidak ada)")
    print(f"total temuan N3+: {found}")

    print("\n--- temuan naturalness (di luar level) ---")
    nat, nat_score, nat_level, nat_flags = collect_naturalness(text, text_flat)
    nat_total = 0
    for n, _w, note in nat:
        nat_total += n
        print(f"  {n}x {note}")
    if not nat:
        print("  (tidak ada)")
    if nat_flags:
        print("  tell-word (hanya flag — jangan tulis ulang otomatis):")
        for n, note in nat_flags:
            print(f"  {n}x {note}")
    print(f"total temuan naturalness: {nat_total}")
    print(f"rewrite_priority_score: {nat_score} ({nat_level})")

    print("\nCatatan: semua angka di atas adalah diagnostik tanpa ambang lolos/gagal.")
    print("Keputusan akhir ada di tangan pembaca (lihat SKILL.md Langkah 5-6).")


if __name__ == "__main__":
    main()
