#!/usr/bin/env python3
"""Tes regresi v2.0.3 — temuan §2.1 dan §2.2 dari rekap diskusi bahasa
Jepang, plus perbaikan F-A-1/F-A-2/F-A-4 dari review kanvas A.

Jalankan dari root repo (atau dari mana saja):
    python3 tools/jlpt-check-rs/tests/v203_regression.py
Keluar 0 bila semua pemeriksaan lolos, 1 bila ada yang gagal.

§2.1 — deteksi kata terlalu sempit: 14 kalimat probe (satu kata N3 per
kalimat) dulu memberi 0 temuan; sekarang tiap kata harus ditemukan di
KEDUA metrik.py (jlpt + humanizer-jepang), dengan level per-sumber.
§2.2 — false positive 〜なり: 「いたくなり、」 (renyoukei なる setelah
i-adjective) dulu ditandai N1; sekarang 0, sementara 〜なり asli tetap
ditandai. Trade-off yang didokumentasikan: 〜なり asli setelah kata
kerja-く (書くなり) ikut tidak ditandai — lihat guard_nari.
F-A-1 — himpunan veto dipersempit (flag ∪ kurasi ∪ pola ∪ kata yang
sudah dikenal): bentuk infleksi kata flag (応援します, 応援する,
協力します) tidak lagi mem-veto kata flag itu sendiri.
F-A-2 — stem guard kini mengenali 、/。 (行き、 tidak lagi ter-flag);
kata yang diawali お (お願い、) dikecualikan dari stem guard karena
お menandai nomina, bukan batang kata kerja.
F-A-4 — baris furigana dibuang sebelum diratakan (phantom あら/えい
hilang); スター di モンスター dijaga kata yang sudah dikenal
(beserta bentuk renyoukei 考え直し/考え込み). Total kamishibai N4
256 -> 234 (fix1); komposisi lengkapnya di manifest v203-A-fix1,
termasuk sisa artefak yang didokumentasikan (あら×1 gabung baris).
F-AF-1 — ごめんなさい dikecualikan dari aturan pemisah stem guard
(frasa baku, bukan batang): ごめんなさい。/、/」/！ = 1; kelanjutan
infleksi (ごめんなさいたから) tetap ditekan, seperti sebelum perbaikan.
F-AF-2 — 簡単に/気持ち/第一部 masuk _CSV_WORD_KNOWN (単に/持ち/一部
di dalamnya tidak lagi ter-flag); ただ/なお lintas-batas TIDAK
diperbaiki (butuh matcher sadar-batas) dan dikunci sebagai = 1 yang
terdokumentasi. Catatan jujur: kriteria tugas sempat menulis "kelima
pemecah = 0", tetapi butir dokumentasi tugas yang sama memerintahkan
ただ/なお hanya didokumentasikan — tes ini mengunci perilaku yang
diperintahkan itu (3 diperbaiki = 0, 2 didokumentasikan = 1).
F-AF-3 — TIDAK diperbaiki: penanda batas \u200b di _ratakan_teks
dicoba dan DITOLAK (diukur: memperbaiki あら 1->0 tetapi juga
memulihkan ごめんなさい 0->1 dan mematahkan kata asli 助け 2->1 di
kamishibai) — jahitan あら tetap = 1, terdokumentasi.
F-AF-4 — だいいち = 0 di kamishibai dikunci sebagai biaya filter
furigana yang diketahui (satu-satunya kemunculan adalah baris
furigana header L10; 第一 bukan kata flag).
Celah yang diketahui: vektor uji-campur (skor humanizer 3/88 yang
dirujuk kriteria lama) tidak ada di tree — skor itu tak dapat
direproduksi dari repo; vektornya tersimpan di luar repo.

Kalimat probe dibundel DI BERKAS INI (bukan berkas luar) supaya tes
tidak bergantung pada /tmp atau berkas lain yang bisa hilang.
"""

import csv
import importlib.util
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))

JLPT_METRIK = os.path.join(ROOT, "jlpt", "scripts", "metrik.py")
HUMANIZER_METRIK = os.path.join(
    ROOT, "humanizer-jepang", "scripts", "metrik.py")
UJI_N4 = os.path.join(
    ROOT, "tools", "jlpt-check-rs", "tests", "vectors", "uji-n4.txt")
KAMISHIBAI = os.path.join(
    ROOT, "tools", "jlpt-check-rs", "tests", "vectors",
    "kamishibai-kanji.txt")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _findings_jlpt(mod, text, level="N4"):
    # Pakai _ratakan_teks modul itu sendiri (bukan re.sub mentah) supaya
    # tes menguji jalur perataan yang sama dengan CLI/MCP — termasuk
    # filter baris furigana (F-A-4).
    return mod.collect_findings(mod._ratakan_teks(text), level)


def _findings_humanizer(mod, text):
    return mod.collect_findings(text, mod._ratakan_teks(text))


def _count_word(findings, word):
    """Hitung kemunculan catatan kata (bukan pola) untuk kata tertentu."""
    total = 0
    for n, note in findings:
        # Catatan kata CSV berbentuk "N3: 挑戦 [bluskyo N1, elzup N3]";
        # catatan kurasi "N3: 挑戦 -> ...". Pola tidak mengandung kata
        # itu setelah "N?: " — bedakan lewat awalan yang sama persis.
        m = re.match(r"N[1-5]: (\S+)", note)
        if m and m.group(1) == word:
            total += n
    return total


def _count_nari(findings):
    total = 0
    for n, note in findings:
        if "〜なり" in note:
            total += n
    return total


# (kalimat, kata N3 yang harus ditemukan)
PROBE_KALIMAT = [
    ("新しい仕事に挑戦したいです。", "挑戦"),
    ("先生を尊敬しています。", "尊敬"),
    ("病気の治療を受けています。", "治療"),
    ("みんなで協力して作りました。", "協力"),
    ("兵士が城を守りました。", "兵士"),
    ("大切な任務があります。", "任務"),
    ("作戦を考えました。", "作戦"),
    ("友達を信頼しています。", "信頼"),
    ("友達と仲直りしました。", "仲直り"),
    ("チームを応援しています。", "応援"),
    ("試合に負けて悔しいです。", "悔しい"),
    ("子どもが成長しました。", "成長"),
    ("日本語を勉強すると決心しました。", "決心"),
    ("秘密を教えてください。", "秘密"),
]


def main():
    failures = []

    def check(name, cond, detail=""):
        print(f"[{'OK  ' if cond else 'GAGAL'}] {name} {detail}")
        if not cond:
            failures.append(name)

    jm = _load("metrik_jlpt_v203", JLPT_METRIK)
    hm = _load("metrik_humanizer_v203", HUMANIZER_METRIK)

    # --- §2.1: indeks CSV termuat, jumlah kata flag persis ---
    flag_j, _, _ = jm._load_vocab_index()
    flag_h, _, _ = hm._load_vocab_index()
    check("csv: jlpt memuat indeks", len(flag_j) > 0, f"kata={len(flag_j)}")
    check("csv: humanizer memuat indeks", len(flag_h) > 0,
          f"kata={len(flag_h)}")
    check("csv: jumlah kata flag sama di kedua berkas",
          len(flag_j) == len(flag_h) == 5638,
          f"jlpt={len(flag_j)} humanizer={len(flag_h)}")
    check("csv: 挑戦 [bluskyo N1, elzup N3]",
          flag_j.get("挑戦") == ("N1", "bluskyo N1, elzup N3"),
          str(flag_j.get("挑戦")))
    check("csv: 尊敬 [bluskyo N3, elzup N3, kaiwa N3]",
          flag_j.get("尊敬") == ("N3", "bluskyo N3, elzup N3, kaiwa N3"),
          str(flag_j.get("尊敬")))

    # --- §2.1: probe 14 kalimat, tiap kalimat tepat 1 temuan kata itu ---
    for kalimat, kata in PROBE_KALIMAT:
        fj = _findings_jlpt(jm, kalimat)
        fh = _findings_humanizer(hm, kalimat)
        check(f"§2.1 jlpt: {kata} ditemukan 1x",
              _count_word(fj, kata) == 1 and sum(n for n, _ in fj) == 1,
              f"temuan={fj}")
        check(f"§2.1 humanizer: {kata} ditemukan 1x",
              _count_word(fh, kata) == 1 and sum(n for n, _ in fh) == 1,
              f"temuan={fh}")

    # --- §2.1: penjaga tumpang-tindih — fragmen di tengah kata lain ---
    for teks, kata, harap, nama in [
        ("実施することが不可欠です。", "施す", 0, "施す di 実施する"),
        ("心を込めて施す。", "施す", 1, "施す mandiri"),
        ("日本へ行ってみたいです", "日本", 0, "日本 (veto kaiwa N5 + minna)"),
        ("不可欠です。", "不可", 0, "不可 di 不可欠"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"§2.1 jlpt: {nama} = {harap}",
              _count_word(fj, kata) == harap, f"temuan={fj}")
        check(f"§2.1 humanizer: {nama} = {harap}",
              _count_word(fh, kata) == harap, f"temuan={fh}")

    # --- §2.1: penjaga — batang kata kerja & sufiks tidak ikut ter-flag ---
    for teks, kata, nama in [
        ("本を読みました。", "読み", "読み (batang 読む)"),
        ("学校へ行きませんでした。", "行き", "行き (batang 行く)"),
        ("田中さんは来ました。", "さん", "さん (sufiks kehormatan)"),
        ("たくさん読みました。", "さん", "さん di たくさん"),
        ("日本語を勉強します。", "日本", "日本 di 日本語"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"§2.1 jlpt: {nama} = 0",
              _count_word(fj, kata) == 0, f"temuan={fj}")
        check(f"§2.1 humanizer: {nama} = 0",
              _count_word(fh, kata) == 0, f"temuan={fh}")

    # --- §2.1: invarian teks bersih — uji-n4 tetap 0 ---
    uji_n4 = open(UJI_N4, encoding="utf-8").read()
    check("§2.1 jlpt: uji-n4 = 0",
          sum(n for n, _ in _findings_jlpt(jm, uji_n4)) == 0,
          str(_findings_jlpt(jm, uji_n4)))
    check("§2.1 humanizer: uji-n4 = 0",
          sum(n for n, _ in _findings_humanizer(hm, uji_n4)) == 0,
          str(_findings_humanizer(hm, uji_n4)))

    # --- §2.2: 〜なり ---
    kasus_nari = [
        ("彼は先生になりました。雨がふらなくなりました。", 0, "なります/ならない"),
        ("暑くて、体がいたくなり、病院に行きました。", 0, "いたくなり (renyoukei なる)"),
        ("寒くなりました。", 0, "〜くなります"),
        ("寒くなった。", 0, "〜くなった"),
        ("見るなり、逃げ出した。", 1, "〜なり asli (見る)"),
        ("ドアを開けるなり、走り出した。", 1, "〜なり asli (開ける)"),
    ]
    for teks, harap, nama in kasus_nari:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"§2.2 jlpt: {nama} = {harap}",
              _count_nari(fj) == harap, f"temuan={fj}")
        check(f"§2.2 humanizer: {nama} = {harap}",
              _count_nari(fh) == harap, f"temuan={fh}")

    # Trade-off guard_nari yang didokumentasikan: 〜なり asli setelah
    # kata kerja-く ikut tidak ditandai. Tes ini MENGUNCI perilaku itu
    # supaya perubahan di masa depan disengaja, bukan kecelakaan.
    fj = _findings_jlpt(jm, "書くなり、逃げ出した。")
    fh = _findings_humanizer(hm, "書くなり、逃げ出した。")
    check("§2.2 jlpt: 書くなり = 0 (trade-off terdokumentasi)",
          _count_nari(fj) == 0, f"temuan={fj}")
    check("§2.2 humanizer: 書くなり = 0 (trade-off terdokumentasi)",
          _count_nari(fh) == 0, f"temuan={fh}")

    # --- F-A-1: bentuk infleksi kata flag tidak mem-veto ---
    # Probe lama memakai 応援しています (kebetulan lolos); yang benar
    # diuji adalah bentuk kamus/polite yang paling umum.
    for teks, kata, nama in [
        ("チームを応援します。", "応援", "応援します (polite)"),
        ("チームを応援する。", "応援", "応援する (kamus)"),
        ("チームを協力します。", "協力", "協力します (polite)"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-A-1 jlpt: {nama} = 1",
              _count_word(fj, kata) == 1 and sum(n for n, _ in fj) == 1,
              f"temuan={fj}")
        check(f"F-A-1 humanizer: {nama} = 1",
              _count_word(fh, kata) == 1 and sum(n for n, _ in fh) == 1,
              f"temuan={fh}")

    # --- F-A-2: stem guard mengenali 、/。 ---
    for teks, kata, harap, nama in [
        ("彼は学校へ行き、友達に会いました。", "行き", 0, "行き、 (renyoukei + 、)"),
        ("彼は学校へ行き。友達に会いました。", "行き", 0, "行き。 (renyoukei + 。)"),
        ("彼は本を読み、友達に会った。", "読み", 0, "読み、 (renyoukei + 、)"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-A-2 jlpt: {nama} = {harap}",
              _count_word(fj, kata) == harap, f"temuan={fj}")
        check(f"F-A-2 humanizer: {nama} = {harap}",
              _count_word(fh, kata) == harap, f"temuan={fh}")
    # Pengecualian お: お願い、 adalah nomina/interjeksi, bukan batang.
    for teks, kata, harap, nama in [
        ("でも、お願い、一度だけ力を貸して！", "願い", 1, "お願い、 (nomina + 、)"),
        ("お願いします！", "願い", 1, "お願いします"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-A-2 jlpt: {nama} = {harap}",
              _count_word(fj, kata) == harap, f"temuan={fj}")
        check(f"F-A-2 humanizer: {nama} = {harap}",
              _count_word(fh, kata) == harap, f"temuan={fh}")

    # --- F-A-4: kamishibai N4 — phantom hilang, total 256 -> 231 ---
    # (fix1: 234; fix2: -3 dari F-AF-2 — 一部/単に/持ち di dalam
    # 第一部/簡単に/気持ち; ただ/なお/あら/ごめんなさい tidak berubah.)
    kam = open(KAMISHIBAI, encoding="utf-8").read()
    fj = _findings_jlpt(jm, kam)
    fh = _findings_humanizer(hm, kam)
    check("F-A-4 jlpt: total kamishibai N4 = 231",
          sum(n for n, _ in fj) == 231,
          f"total={sum(n for n, _ in fj)}")
    check("F-A-4 humanizer: total kamishibai N4 = 231",
          sum(n for n, _ in fh) == 231,
          f"total={sum(n for n, _ in fh)}")
    for kata, harap, nama in [
        ("スター", 0, "スター di モンスター"),
        ("あら", 1, "あら (sisa 1 artefak gabung baris — F-AF-3: penanda batas dicoba dan ditolak, lihat manifest)"),
        ("えい", 0, "えい (furigana ねえいっしょ)"),
        ("考え", 0, "考え di 考え直す/考え込む"),
        ("行き", 0, "行き、 (F-A-2)"),
        ("一生", 3, "一生 di 一生懸命"),
        ("懸命", 3, "懸命 di 一生懸命"),
        ("願い", 2, "願い di お願い/お願いします"),
        ("一部", 0, "一部 di 第一部 (F-AF-2)"),
        ("単に", 0, "単に di 簡単に (F-AF-2)"),
        ("持ち", 0, "持ち di 気持ち (F-AF-2)"),
        ("だいいち", 0, "だいいち (F-AF-4: biaya filter furigana — hanya hidup di baris furigana header L10; 第一 bukan kata flag)"),
    ]:
        check(f"F-A-4 jlpt: {nama} = {harap}",
              _count_word(fj, kata) == harap,
              f"dapat={_count_word(fj, kata)}")
        check(f"F-A-4 humanizer: {nama} = {harap}",
              _count_word(fh, kata) == harap,
              f"dapat={_count_word(fh, kata)}")

    # --- F-AF-1: ごめんなさい dikecualikan dari aturan pemisah ---
    # Frasa baku/interjeksi, bukan batang kata kerja: keempat bentuk
    # pemisah = 1 di kedua berkas. Kelanjutan infleksi (た) tetap
    # ditekan — pengecualian hanya berlaku untuk pemisah kalimat.
    for teks, nama in [
        ("ごめんなさい。", "ごめんなさい。"),
        ("ごめんなさい、", "ごめんなさい、"),
        ("「ごめんなさい」", "「ごめんなさい」"),
        ("ごめんなさい！", "ごめんなさい！"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-AF-1 jlpt: {nama} = 1",
              _count_word(fj, "ごめんなさい") == 1
              and sum(n for n, _ in fj) == 1,
              f"temuan={fj}")
        check(f"F-AF-1 humanizer: {nama} = 1",
              _count_word(fh, "ごめんなさい") == 1
              and sum(n for n, _ in fh) == 1,
              f"temuan={fh}")
    fj = _findings_jlpt(jm, "ごめんなさいたから")
    fh = _findings_humanizer(hm, "ごめんなさいたから")
    check("F-AF-1 jlpt: ごめんなさい + た = 0 (guard infleksi utuh)",
          _count_word(fj, "ごめんなさい") == 0
          and sum(n for n, _ in fj) == 0,
          f"temuan={fj}")
    check("F-AF-1 humanizer: ごめんなさい + た = 0 (guard infleksi utuh)",
          _count_word(fh, "ごめんなさい") == 0
          and sum(n for n, _ in fh) == 0,
          f"temuan={fh}")
    # Batas pengecualian: stem guard pemisah untuk batang verba utuh.
    for teks, kata, nama in [
        ("彼は学校へ行き、友達に会いました。", "行き", "行き、"),
        ("彼は学校へ行き。友達に会いました。", "行き", "行き。"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-AF-1 jlpt: {nama} tetap 0",
              _count_word(fj, kata) == 0, f"temuan={fj}")
        check(f"F-AF-1 humanizer: {nama} tetap 0",
              _count_word(fh, kata) == 0, f"temuan={fh}")

    # --- F-AF-2: 簡単に/気持ち/第一部 masuk _CSV_WORD_KNOWN ---
    # Tiga pemecah yang diperbaiki kode: fragmen di dalamnya = 0.
    for teks, kata, nama in [
        ("第一部：漢字・ふりがな版", "一部", "一部 di 第一部"),
        ("うらやましい気持ちは消えませんでした。", "持ち", "持ち di 気持ち"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-AF-2 jlpt: {nama} = 0",
              _count_word(fj, kata) == 0 and sum(n for n, _ in fj) == 0,
              f"temuan={fj}")
        check(f"F-AF-2 humanizer: {nama} = 0",
              _count_word(fh, kata) == 0 and sum(n for n, _ in fh) == 0,
              f"temuan={fh}")
    # 簡単に…: 単に = 0; total 1 karena 倒す (N3) yang memang kata flag.
    fj = _findings_jlpt(jm, "簡単に倒すことができた。")
    fh = _findings_humanizer(hm, "簡単に倒すことができた。")
    check("F-AF-2 jlpt: 単に di 簡単に = 0",
          _count_word(fj, "単に") == 0 and sum(n for n, _ in fj) == 1,
          f"temuan={fj}")  # total 1 karena 倒す (N3)
    check("F-AF-2 humanizer: 単に di 簡単に = 0",
          _count_word(fh, "単に") == 0 and sum(n for n, _ in fh) == 1,
          f"temuan={fh}")  # total 1 karena 倒す (N3)
    # ただ/なお lintas-batas TIDAK diperbaiki (butuh matcher
    # sadar-batas, di luar ronde ini) — dikunci sebagai = 1 yang
    # terdokumentasi, bukan disembunyikan.
    for teks, kata, nama in [
        ("門が閉まっただと！！", "ただ", "ただ lintas-batas (閉まった+だと)"),
        ("立派なお城。", "なお", "なお lintas-batas (立派な+お城)"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-AF-2 jlpt: {nama} = 1 (terdokumentasi)",
              _count_word(fj, kata) == 1 and sum(n for n, _ in fj) == 1,
              f"temuan={fj}")
        check(f"F-AF-2 humanizer: {nama} = 1 (terdokumentasi)",
              _count_word(fh, kata) == 1 and sum(n for n, _ in fh) == 1,
              f"temuan={fh}")
    # Kontrol: tidak ada veto massal — kata mandiri + majemuk tetap 1.
    for teks, kata, harap_total, nama in [
        ("単に言えばいい。", "単に", 1, "単に mandiri"),
        ("一部が必要です。", "一部", 1, "一部 mandiri"),
        ("彼は気持ちを持ち上げた。", "持ち", 1, "持ち mandiri (持ち上げる)"),
        ("一生懸命がんばった。", "一生", 2, "一生 di 一生懸命"),
        ("一生懸命がんばった。", "懸命", 2, "懸命 di 一生懸命"),
        ("城を見守る。", "守る", 1, "守る di 見守る"),
        ("チームを応援します。", "応援", 1, "応援 (F-A-1, tetap)"),
    ]:
        fj = _findings_jlpt(jm, teks)
        fh = _findings_humanizer(hm, teks)
        check(f"F-AF-2 jlpt: {nama} = 1",
              _count_word(fj, kata) == 1
              and sum(n for n, _ in fj) == harap_total,
              f"temuan={fj}")
        check(f"F-AF-2 humanizer: {nama} = 1",
              _count_word(fh, kata) == 1
              and sum(n for n, _ in fh) == harap_total,
              f"temuan={fh}")

    # --- F-AF-3: jahitan あら — TIDAK diperbaiki (terdokumentasi) ---
    # Penanda batas \u200b di _ratakan_teks dicoba dan DITOLAK: ia
    # memperbaiki あら 1->0 tetapi juga memulihkan ごめんなさい 0->1
    # (putusnya penekanan た di kamishibai L628) dan mematahkan kata
    # asli 助け 2->1 (助けが必要 terbelah jahitan) — dua kata lain
    # berubah, melanggar syarat ronde ini. Jahitan tetap = 1.
    fj = _findings_jlpt(jm, "じゃあ\nもん し\nらないんだ")
    fh = _findings_humanizer(hm, "じゃあ\nもん し\nらないんだ")
    check("F-AF-3 jlpt: jahitan あら = 1 (terdokumentasi, tidak diperbaiki)",
          _count_word(fj, "あら") == 1 and sum(n for n, _ in fj) == 1,
          f"temuan={fj}")
    check("F-AF-3 humanizer: jahitan あら = 1 (terdokumentasi, tidak diperbaiki)",
          _count_word(fh, "あら") == 1 and sum(n for n, _ in fh) == 1,
          f"temuan={fh}")

    # --- F-A-6: CSV baris 13112 — reading 賛成 sudah diperbaiki ---
    # Reading tidak dipakai loader, jadi jumlah flag tetap 5638
    # (sudah dikunci di atas); di sini hanya kunci datanya.
    with open(os.path.join(ROOT, "jlpt", "data",
                           "vocab-combined-index.csv"),
              encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    check("F-A-6: jumlah baris CSV = 14995",
          len(rows) == 14995, f"baris={len(rows)}")
    # DictReader melewati header: rows[n] = baris berkas n+2.
    # Baris 13112 (rusak) = rows[13110]; baris 13113 (kembar) = rows[13111].
    check("F-A-6: baris 13112 reading 賛成 = さんせい",
          rows[13110]["expression"] == "賛成"
          and rows[13110]["reading"] == "さんせい"
          and rows[13110]["level_bluskyo"] == "N3"
          and rows[13110]["minna_lesson"] == ""
          and rows[13110]["sources"] == "bluskyo",
          str(rows[13110]))
    check("F-A-6: baris 13113 (kembar sehat) tidak berubah",
          rows[13111]["expression"] == "賛成"
          and rows[13111]["reading"] == "さんせい"
          and rows[13111]["level_bluskyo"] == "N1",
          str(rows[13111]))

    print()
    if failures:
        print(f"REGRESI v2.0.3: {len(failures)} GAGAL: {failures}")
        return 1
    print("REGRESI v2.0.3: SEMUA LOLOS.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
