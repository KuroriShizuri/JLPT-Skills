#!/usr/bin/env python3
"""Perbaiki kolom level_elzup / level_bluskyo di vocab-combined-index.csv.

Latar: merge agent B mengisi level_elzup dari TAG PERTAMA di string tags
elzup all.csv ("JLPT JLPT_2 JLPT_3" -> N2). Tapi elzup sendiri menaruh kata
di file per-level (src/n5.csv ... src/n1.csv) — file itulah klasifikasi
elzup yang sebenarnya. 2.331 dari 7.972 baris all.csv punya >1 tag level,
dan 2.732 baris indeks berbeda dari penempatan file per-level (termasuk
baris yang level_elzup-nya kosong padahal kata itu ada di file per-level).

Aturan perbaikan (mekanis, bisa diverifikasi ulang):
  - level_elzup  = level file per-level TERENDAH yang memuat ekspresi itu
    (n5 < n4 < n3 < n2 < n1). File per-level mencakup semua 7.972 ekspresi.
  - level_bluskyo = level file per-level TERENDAH (n*_vocab_cleaned.csv,
    kunci (kanji, reading); fallback kunci kanji saja).
  - level_kaiwa TIDAK disentuh (format sumber berbeda, tidak bisa dicek
    mekanis dengan cara yang sama).
  - File SUMBER tidak disentuh sama sekali — hanya indeks gabungan
    (file turunan) yang diperbaiki.

Penerimaan: setelah jalan, perbandingan ulang terhadap file per-level
harus 0 beda; semua kata vocab-n5-min.csv harus level_elzup=N5 dan
vocab-n4-min.csv harus level_elzup=N4/N5.
"""

import csv
import os
import shutil

STAGE = os.path.expanduser("~/workspace/jlpt-skills-v11")
INDEX = os.path.join(STAGE, "jlpt/data/vocab-combined-index.csv")
ELZUP_SRC = "/home/hatch/workspace/jlpt-scrape-full/elzup-jlpt-word-list/src"
BLUSKYO = "/home/hatch/workspace/jlpt-scrape/bluskyo-jlpt-vocabulary"
BACKUP = os.path.expanduser("~/workspace/tmp/vocab-combined-index.csv.pre-levelfix")


def build_elzup():
    member = {}
    for lv in ("n5", "n4", "n3", "n2", "n1"):
        with open(os.path.join(ELZUP_SRC, lv + ".csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = (r.get("expression") or "").strip()
                if not e:
                    continue
                L = "N" + lv[1]
                # "Terendah" = level paling awal/dasar (N5=5 paling besar
                # angkanya). Jangan tertukar: N1 itu level TERTINGGI.
                if e not in member or int(L[1]) > int(member[e][1]):
                    member[e] = L
    return member


def build_bluskyo():
    by_pair, by_expr = {}, {}
    for lv in ("n5", "n4", "n3", "n2", "n1"):
        with open(os.path.join(BLUSKYO, lv + "_vocab_cleaned.csv"),
                  encoding="utf-8") as f:
            for r in csv.DictReader(f):
                e = (r.get("Kanji") or "").strip()
                rd = (r.get("Reading") or "").strip()
                if not e:
                    continue
                L = "N" + lv[1]
                for d, k in ((by_pair, (e, rd)), (by_expr, e)):
                    if k not in d or int(L[1]) > int(d[k][1]):
                        d[k] = L
    return by_pair, by_expr


def main():
    elzup = build_elzup()
    b_pair, b_expr = build_bluskyo()
    print(f"elzup membership: {len(elzup)} | bluskyo: {len(b_pair)} pasangan")

    if not os.path.exists(BACKUP):
        shutil.copy2(INDEX, BACKUP)
        print("backup:", BACKUP)
    else:
        print("backup sudah ada, tidak ditimpa:", BACKUP)

    with open(INDEX, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
        fields = list(rows[0].keys()) if rows else []
    n_elzup = n_bluskyo = 0
    for r in rows:
        srcs = (r.get("sources") or "").split(";")
        if "elzup" in srcs:
            new = elzup.get(r["expression"])
            if new and r["level_elzup"] != new:
                r["level_elzup"] = new
                n_elzup += 1
        if "bluskyo" in srcs:
            new = (b_pair.get((r["expression"], r["reading"]))
                   or b_expr.get(r["expression"]))
            if new and r["level_bluskyo"] != new:
                r["level_bluskyo"] = new
                n_bluskyo += 1
    with open(INDEX, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"baris diubah: level_elzup {n_elzup}, level_bluskyo {n_bluskyo}")

    # Verifikasi ulang: 0 beda terhadap file per-level.
    bad_e = bad_b = 0
    for r in rows:
        srcs = (r.get("sources") or "").split(";")
        if "elzup" in srcs and r["expression"] in elzup:
            if r["level_elzup"] != elzup[r["expression"]]:
                bad_e += 1
        if "bluskyo" in srcs:
            new = (b_pair.get((r["expression"], r["reading"]))
                   or b_expr.get(r["expression"]))
            if new and r["level_bluskyo"] != new:
                bad_b += 1
    print(f"verifikasi: selisih elzup {bad_e}, selisih bluskyo {bad_b}")

    # Penerimaan terhadap CSV ringkas v1.1.0 (dibangun dari file per-level).
    # Kunci HARUS (expression, reading): satu ekspresi bisa punya beberapa
    # baris dengan bacaan berbeda; kunci ekspresi saja memberi hasil acak.
    for fname, want in (("vocab-n5-min.csv", {"N5"}),
                        ("vocab-n4-min.csv", {"N5", "N4"})):
        path = os.path.join(STAGE, "jlpt/data", fname)
        with open(path, encoding="utf-8") as f:
            words = [(r["expression"], r["reading"]) for r in csv.DictReader(f)]
        idx = {(r["expression"], r["reading"]): r for r in rows}
        bad = [(w, idx[w]["level_elzup"]) for w in words
               if w in idx and idx[w]["level_elzup"] not in want]
        missing = [w for w in words if w not in idx]
        print(f"{fname}: {len(words)} baris, {len(bad)} tidak cocok, "
              f"{len(missing)} tidak ada di indeks (kunci gabungan "
              "ekspresi+bacaan; 'tidak ada' biasanya artefak format kunci "
              "seperti '足; 脚' atau bacaan 'いく; ゆく'); "
              f"contoh tidak cocok: {bad[:5]}")


if __name__ == "__main__":
    main()
