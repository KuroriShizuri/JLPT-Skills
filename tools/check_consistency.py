#!/usr/bin/env python3
"""check_consistency.py — verifikasi konsistensi putusan level bundle.

Membandingkan 4 sumber untuk setiap pola yang diputuskan:
  (a) jlpt/scripts/metrik.py
  (b) humanizer-jepang/scripts/metrik.py
  (c) tools/jlpt-check-rs/src/main.rs
  (d) jlpt/data/level-per-source.csv (kolom "putusan bundle")
Plus: jlpt/data/grammar/grammar-index-combined.csv (kolom level_bundle).

DAFTAR POLA DIBACA DARI CSV (jlpt/data/level-per-source.csv), bukan
hardcoded di sini. Aturan umum dari label putusan bundle:
  N3 -> N3PLUS (ketiga berkas)
  N2 -> N3PLUS + N2_PATTERNS (jlpt/rs); N3PLUS saja (humanizer)
  N1 -> N3PLUS + N2_PATTERNS + N1_PATTERNS (jlpt/rs); N3PLUS saja (humanizer)
  N4 -> N4_PATTERNS (jlpt/rs); TIDAK ADA (humanizer)
  N5 -> TIDAK ADA (ketiga berkas)
  whitelist / dihapus -> TIDAK ADA (ketiga berkas)
  lisan/slang -> kasus khusus (lihat SPECIAL di bawah)
Pengecualian terhadap aturan umum dicatat di SPECIAL dengan alasannya.
File data SUMBER (hanabira/jpnotes/dll.) TIDAK dicek di sini — nilainya
memang boleh beda dari putusan bundle; itulah gunanya tabel per-sumber.

べし TIDAK ada di indeks gabungan (indeks hanya memuat hanabira +
jpnotes; dasar べし adalah edewakaru + elon.io yang bukan sumber data
yang dibundel). Menambah baris sintetis akan merusak asal-usul indeks,
jadi checker melaporkannya sebagai info "tidak ada di indeks" — BUKAN
mismatch, dan tidak menggagalkan pemeriksaan.

Jalankan dari root bundle:  python3 tools/check_consistency.py
Keluar 0 bila 0 mismatch, 1 bila ada mismatch.
"""
import ast
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JLPT_PY = ROOT / "jlpt" / "scripts" / "metrik.py"
HUM_PY = ROOT / "humanizer-jepang" / "scripts" / "metrik.py"
RUST = ROOT / "tools" / "jlpt-check-rs" / "src" / "main.rs"
CSV_PER_SOURCE = ROOT / "jlpt" / "data" / "level-per-source.csv"
INDEX = ROOT / "jlpt" / "data" / "grammar" / "grammar-index-combined.csv"

LIST_NAMES_PY = ["N4_PATTERNS", "N3PLUS_PATTERNS", "N3PLUS_REGEX",
                 "N3PLUS_WORDS", "N2_PATTERNS", "N1_PATTERNS",
                 "ARCHAIC_PATTERNS"]
LIST_NAMES_RS = LIST_NAMES_PY  # nama list sama di Rust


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


def parse_py_lists(path):
    """Kembalikan {nama_list: {pola: label}} dari berkas Python (via ast)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id in LIST_NAMES_PY:
                entries = {}
                if isinstance(node.value, ast.List):
                    for elt in node.value.elts:
                        if isinstance(elt, ast.Tuple) and len(elt.elts) >= 2:
                            pat = elt.elts[0]
                            note = elt.elts[1]
                            if isinstance(pat, ast.Constant) and isinstance(note, ast.Constant):
                                entries[pat.value] = label_of(note.value)
                out[target.id] = entries
    return out


def parse_rs_lists(path):
    """Kembalikan {nama_list: {pola: label}} dari berkas Rust (via regex)."""
    text = path.read_text(encoding="utf-8")
    # Abaikan komentar baris (// ...) supaya entri yang dikomentari
    # tidak terhitung sebagai entri aktif (celah checker, temuan F4
    # v2.0.1 fix1: niattate yang dikomentari lolos sebagai "ada").
    # Aman di berkas ini: tidak ada literal string yang memuat //.
    text = re.sub(r"//.*", "", text)
    out = {}
    for name in LIST_NAMES_RS:
        m = re.search(r"const " + name + r": &\[[^\]]*\] = &\[(.*?)\n\];",
                      text, re.DOTALL)
        if not m:
            out[name] = {}
            continue
        entries = {}
        for pm, nm in re.findall(r'p\("([^"]*)",\s*"([^"]*)"', m.group(1)):
            entries[pm] = label_of(nm)
        out[name] = entries
    # Regex findings: tiga konstanta NOTE di fn regex_findings.
    regex_notes = {}
    for const, key in (("YOU_TO_NOTE", "ようとする"),
                       ("SAE_BA_NOTE", "さえ〜ば"),
                       ("NEE_NOTE", "さねえ")):
        m = re.search(re.escape(const) + r': &str = "([^"]*)"', text)
        if m:
            regex_notes[key] = label_of(m.group(1))
    out["REGEX_NOTES"] = regex_notes
    return out


def parse_py_regex_notes(path):
    """Kembalikan {kunci: label} untuk N3PLUS_REGEX (via ast)."""
    lists = parse_py_lists(path)
    regex = lists.get("N3PLUS_REGEX", {})
    out = {}
    for pat, label in regex.items():
        if "ようと" in pat or "うと" in pat:
            out["ようとする"] = label
        elif "さえ" in pat and "ば" in pat:
            out["さえ〜ば"] = label
        elif "ねえ" in pat:
            out["さねえ"] = label
        else:
            out[pat] = label
    return out


def norm(s):
    s = (s or "").strip().lower()
    if s.startswith("lisan/slang"):
        return "slang"
    return s.replace("〜", "").replace(" ", "")


def key_norm(s):
    """Normalisasi kunci pola untuk pencocokan indeks (spasi, tilde, ～ awal)."""
    s = (s or "").strip().lower()
    s = s.replace("～", "〜").replace(" ", "").replace("　", "")
    return s.lstrip("〜")


# Pola yang kuncinya di indeks gabungan berbeda dari nama putusan bundle.
INDEX_ALIAS = {"させぬ": "ぬ (klasik)"}

# Pola yang entri kodenya memakai potongan berbeda dari nama putusan bundle.
CODE_KEY = {"べきだ": "べき"}

# Pengecualian terhadap aturan umum (pola -> {file: ekspektasi}).
# "ABSENT" = tidak boleh ada di list deteksi manapun pada file itu.
# "REGEX" = entri regex (bukan list pola).
# Alasan tiap pengecualian:
# - ようとする / さえ〜ば: pola regex (butuh pencocokan konteks), bukan
#   list pola biasa — di ketiga berkas.
# - さねえ: bentuk lisan (kontraksi ねえ), dideteksi lewat regex + daftar
#   kuno di jlpt/Rust; humanizer hanya regex (tidak punya ARCHAIC).
# - させん: bentuk lisan (negasi ん), di N3PLUS + ARCHAIC di jlpt/Rust;
#   humanizer hanya N3PLUS (tidak punya ARCHAIC).
# - かねない: putusan N2, tetapi hanya ada di N3PLUS di ketiga berkas —
#   entri N2_PATTERNS tidak pernah dibuat untuk pola ini (keadaan kode
#   sejak v1.1.0; detektor tetap menandainya N2 lewat label N3PLUS).
SPECIAL = {
    "ようとする": {"jlpt": {"REGEX": "N3"}, "hum": {"REGEX": "N3"},
                  "rs": {"REGEX": "N3"}},
    "さえ〜ば": {"jlpt": {"REGEX": "N3"}, "hum": {"REGEX": "N3"},
                "rs": {"REGEX": "N3"}},
    "さねえ": {"jlpt": {"REGEX": "slang", "ARCHAIC_PATTERNS": "slang"},
               "hum": {"REGEX": "slang"},
               "rs": {"REGEX": "slang", "ARCHAIC_PATTERNS": "slang"}},
    "させん": {"jlpt": {"N3PLUS_PATTERNS": "slang", "ARCHAIC_PATTERNS": "slang"},
               "hum": {"N3PLUS_PATTERNS": "slang"},
               "rs": {"N3PLUS_PATTERNS": "slang", "ARCHAIC_PATTERNS": "slang"}},
    "かねない": {"jlpt": {"N3PLUS_PATTERNS": "N2"},
                 "hum": {"N3PLUS_PATTERNS": "N2"},
                 "rs": {"N3PLUS_PATTERNS": "N2"}},
}

# Label putusan bundle yang dikenal (setelah label_norm()).
KNOWN_LABELS = {"N1", "N2", "N3", "N4", "N5", "whitelist", "dihapus", "slang"}


def label_norm(s):
    """Normalisasi label putusan bundle dari CSV (N-level huruf besar
    dipertahankan; 'lisan/slang, ...' -> 'slang')."""
    s = (s or "").strip()
    if s.startswith("lisan/slang"):
        return "slang"
    return s


def expected_from_label(label):
    """Turunkan ekspektasi kehadiran kode dari label putusan bundle.

    Kembalikan {file: {list: label}} atau "ABSENT". Lihat docstring modul
    untuk aturan umumnya. Pola di SPECIAL tidak memakai fungsi ini.
    """
    if label in ("N3",):
        return {"jlpt": {"N3PLUS_PATTERNS": "N3"},
                "hum": {"N3PLUS_PATTERNS": "N3"},
                "rs": {"N3PLUS_PATTERNS": "N3"}}
    if label == "N2":
        return {"jlpt": {"N3PLUS_PATTERNS": "N2", "N2_PATTERNS": "N2"},
                "hum": {"N3PLUS_PATTERNS": "N2"},
                "rs": {"N3PLUS_PATTERNS": "N2", "N2_PATTERNS": "N2"}}
    if label == "N1":
        return {"jlpt": {"N3PLUS_PATTERNS": "N1", "N2_PATTERNS": "N1",
                         "N1_PATTERNS": "N1"},
                "hum": {"N3PLUS_PATTERNS": "N1"},
                "rs": {"N3PLUS_PATTERNS": "N1", "N2_PATTERNS": "N1",
                       "N1_PATTERNS": "N1"}}
    if label == "N4":
        return {"jlpt": {"N4_PATTERNS": "N4"},
                "hum": "ABSENT",
                "rs": {"N4_PATTERNS": "N4"}}
    if label in ("N5", "whitelist", "dihapus"):
        return {"jlpt": "ABSENT", "hum": "ABSENT", "rs": "ABSENT"}
    raise ValueError(f"label putusan bundle tidak dikenal: {label!r}")


# Bentuk turunan yang harus membawa label yang sama dengan bentuk dasar.
DERIVED = {
    "ざるを得ない": ["ざるを得ません", "ざるをえない", "ざるをえません"],
    "かねる": ["かねません"],
    "ずにはいられない": ["ずにはいられません"],
    "てたまらない": ["てたまり"],
    "てしかたがない": ["てしかたが"],
    "てしょうがない": ["てしょうが"],
    "ものだ": ["ものです", "もんだ"],
    "べきだ": ["べき"],
}
# CATATAN: ものではない BUKAN turunan ものだ — pola mandiri N2
# (indeks "～ものではない": hanabira N2). Dulu ada di daftar ini dan
# memaksa label N3, padahal detektor (dan indeks) menaruhnya N2.
# Dihapus dari DERIVED ronde 3 (V2).

ALL_DETECTION_LISTS = ["N4_PATTERNS", "N3PLUS_PATTERNS", "N3PLUS_WORDS",
                       "N2_PATTERNS", "N1_PATTERNS", "ARCHAIC_PATTERNS"]

# Keputusan untuk entri detektor yang labelnya berbeda dari level_bundle
# indeks gabungan, DI LUAR baris CSV (baris CSV sudah diverifikasi di
# bagian 8 — putusan tabel di sana yang berlaku). Format:
#   pola -> (label detektor, dasar putusan)
# Pola yang labelnya berbeda dari indeks dan TIDAK ada di sini = mismatch.
# Diisi berdasarkan analisis V2 ronde 3 (lihat docs/detector-vs-index.md).
DETECTOR_VS_INDEX_DECISIONS = {
    # (kosong untuk saat ini — run pertama akan menunjukkan apakah ada
    #  yang perlu dicatat di sini)
}


def check_file_presence(pat, expected, lists, regex_notes, fname):
    """Kembalikan daftar mismatch untuk satu pola di satu file."""
    out = []
    lookup = CODE_KEY.get(pat, pat)
    if expected == "ABSENT":
        for lst in ALL_DETECTION_LISTS:
            if lookup in lists.get(lst, {}):
                out.append(f"{fname}: {pat} SEHARUSNYA tidak ada, tapi ada di "
                           f"{lst} ({lists[lst][lookup]})")
        for key in regex_notes:
            if pat in key or key in pat:
                out.append(f"{fname}: {pat} SEHARUSNYA tidak ada, tapi ada di REGEX")
        return out
    for lst, label in expected.items():
        if lst == "REGEX":
            got = regex_notes.get(pat)
            if got is None:
                out.append(f"{fname}: {pat} HILANG dari REGEX (harap {label})")
            elif got != label:
                out.append(f"{fname}: {pat} label REGEX {got}, harap {label}")
            continue
        got = lists.get(lst, {}).get(lookup)
        if got is None:
            out.append(f"{fname}: {pat} HILANG dari {lst} (harap {label})")
        elif got != label:
            out.append(f"{fname}: {pat} label {lst} {got}, harap {label}")
    return out


def main():
    mismatches = []
    infos = []
    jlpt = parse_py_lists(JLPT_PY)
    hum = parse_py_lists(HUM_PY)
    rs = parse_rs_lists(RUST)
    jlpt_regex = parse_py_regex_notes(JLPT_PY)
    hum_regex = parse_py_regex_notes(HUM_PY)
    rs_regex = rs.get("REGEX_NOTES", {})

    # 1. Baca daftar pola dari CSV per-sumber (SUMBER KEBENARAN).
    with open(CSV_PER_SOURCE, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print(f"CSV per-sumber: {len(rows)} pola")
    seen = set()
    bundle = {}  # pola -> label ternormalisasi
    for r in rows:
        pat = (r.get("pola") or "").strip()
        lab = label_norm(r.get("putusan bundle", ""))
        if not pat:
            mismatches.append("CSV: baris tanpa nama pola")
            continue
        if pat in seen:
            mismatches.append(f"CSV: pola {pat} muncul 2x")
        seen.add(pat)
        if lab not in KNOWN_LABELS:
            mismatches.append(f"CSV: {pat} label putusan bundle tidak dikenal: "
                              f"'{r.get('putusan bundle')}'")
            continue
        bundle[pat] = lab

    # 2. Kehadiran kode per pola (ekspektasi diturunkan dari label CSV,
    #    kecuali pola di SPECIAL).
    for pat, lab in bundle.items():
        if pat in SPECIAL:
            exp = SPECIAL[pat]
        else:
            try:
                exp = expected_from_label(lab)
            except ValueError as e:
                mismatches.append(str(e))
                continue
        mismatches += check_file_presence(pat, exp["jlpt"], jlpt, jlpt_regex,
                                          "jlpt/metrik.py")
        mismatches += check_file_presence(pat, exp["hum"], hum, hum_regex,
                                          "humanizer/metrik.py")
        mismatches += check_file_presence(pat, exp["rs"], rs, rs_regex,
                                          "main.rs")

    # 3. Bentuk turunan membawa label yang sama.
    for base, forms in DERIVED.items():
        base_label = bundle.get(base)
        if base_label is None:
            mismatches.append(f"DERIVED: pola dasar {base} tidak ada di CSV")
            continue
        for form in forms:
            for fname, lists in (("jlpt/metrik.py", jlpt),
                                 ("humanizer/metrik.py", hum),
                                 ("main.rs", rs)):
                for lst in ALL_DETECTION_LISTS:
                    if form in lists.get(lst, {}):
                        if lists[lst][form] != base_label:
                            mismatches.append(
                                f"{fname}: turunan {form} label {lists[lst][form]}, "
                                f"harap {base_label} (sama dengan {base})")

    # 4. "もの" telanjang tidak boleh jadi entri pola.
    for fname, lists in (("jlpt/metrik.py", jlpt),
                         ("humanizer/metrik.py", hum),
                         ("main.rs", rs)):
        if "もの" in lists.get("N3PLUS_PATTERNS", {}):
            mismatches.append(f"{fname}: entri 'もの' telanjang ada di N3PLUS "
                              "(nomina biasa tidak boleh ditandai)")

    # 5. Guard こちらこそ ada dan menyebut frasa itu.
    for path, fname in ((JLPT_PY, "jlpt/metrik.py"), (HUM_PY, "humanizer/metrik.py")):
        text = path.read_text(encoding="utf-8")
        if "こちらこそ" not in text:
            mismatches.append(f"{fname}: guard こちらこそ tidak ditemukan")
    rs_text = RUST.read_text(encoding="utf-8")
    if "こちらこそ" not in rs_text:
        mismatches.append("main.rs: guard こちらこそ tidak ditemukan")

    # 6. Keseluruhan list harus identik antara jlpt Python dan Rust.
    # (N3PLUS_REGEX dikecualikan: Rust mengimplementasi regex sebagai loop
    # tangan, bukan list — dicocokkan lewat REGEX_NOTES di bawah.)
    for lst in LIST_NAMES_PY:
        if lst == "N3PLUS_REGEX":
            continue
        a, b = jlpt.get(lst, {}), rs.get(lst, {})
        if a != b:
            only_a = sorted(set(a) - set(b))
            only_b = sorted(set(b) - set(a))
            diff_label = sorted(k for k in set(a) & set(b) if a[k] != b[k])
            mismatches.append(f"LIST {lst}: Python vs Rust berbeda "
                              f"(hanya Python: {only_a[:5]}, hanya Rust: {only_b[:5]}, "
                              f"beda label: {[(k, a[k], b[k]) for k in diff_label[:5]]})")
    if jlpt_regex != rs_regex:
        mismatches.append(f"REGEX_NOTES: Python {jlpt_regex} vs Rust {rs_regex}")

    # 7. N3PLUS jlpt vs humanizer harus identik (pola + regex + kata).
    for lst in ("N3PLUS_PATTERNS", "N3PLUS_WORDS"):
        a, b = jlpt.get(lst, {}), hum.get(lst, {})
        if a != b:
            mismatches.append(f"LIST {lst}: jlpt vs humanizer berbeda "
                              f"(hanya jlpt: {sorted(set(a) - set(b))[:5]}, "
                              f"hanya humanizer: {sorted(set(b) - set(a))[:5]})")
    if jlpt_regex != hum_regex:
        mismatches.append(f"REGEX: jlpt {jlpt_regex} vs humanizer {hum_regex}")

    # 8. Indeks gabungan: level_bundle harus sama dengan putusan bundle.
    #    Pola CSV yang tidak ada di indeks dilaporkan sebagai info, bukan
    #    mismatch (contoh: べし — dasarnya bukan hanabira/jpnotes).
    with open(INDEX, encoding="utf-8") as f:
        index_rows = list(csv.DictReader(f))
    by_pola = {}
    for r in index_rows:
        by_pola.setdefault(r["pola"], []).append(r)
    print(f"Indeks gabungan: {len(index_rows)} baris")
    for pat, lab in bundle.items():
        if lab == "dihapus":
            if pat in by_pola:
                mismatches.append(f"INDEX: {pat} SEHARUSNYA tidak ada (dihapus)")
            continue
        rows = by_pola.get(pat, []) or by_pola.get(INDEX_ALIAS.get(pat, ""), [])
        if not rows:
            # Cari kecocokan setelah normalisasi (spasi, tilde, ～ awal,
            # awalan seperti "Noun"/"Verbる" pada judul hanabira).
            # Hanya arah "pola detektor terkandung dalam pola indeks"
            # (want in key) — arah sebaliknya (key in want) menghasilkan
            # cocok palsu, mis. "てほしい" cocok ke "〜ほしい" (pola lain)
            # atau "たらいいのに" cocok ke "〜たら" + "～のに".
            want = key_norm(pat)
            rows = [r for key, rs_ in by_pola.items()
                    for r in rs_
                    if want and len(key_norm(key)) >= 2
                    and want in key_norm(key)]
        if not rows:
            infos.append(f"INDEX: {pat} tidak ada di indeks gabungan "
                         f"(bukan mismatch — dasarnya bukan hanabira/jpnotes)")
            continue
        if lab == "whitelist":
            # Representasi whitelist: level_bundle kosong.
            got = {norm(r.get("level_bundle", "")) for r in rows}
            if got != {""}:
                mismatches.append(f"INDEX: {pat} level_bundle {sorted(got)}, "
                                  "harap kosong (whitelist)")
            continue
        got = {norm(r.get("level_bundle", "")) for r in rows}
        if norm(lab) not in got:
            mismatches.append(f"INDEX: {pat} level_bundle {sorted(got)}, "
                              f"harap '{lab}'")

    # 9. SETIAP entri detektor vs level_bundle indeks (V2 ronde 3).
    #    Bagian 8 hanya memeriksa pola CSV; bagian ini memeriksa semua
    #    entri detektor — termasuk yang tidak ada di CSV.
    #    - N3PLUS_WORDS dilewati (kosakata, bukan pola tata bahasa).
    #    - Bentuk turunan (DERIVED) dilewati (diverifikasi di bagian 3
    #      terhadap pola dasarnya).
    #    - Pencocokan: exact key_norm dulu; kalau tidak ada, substring
    #      (dilaporkan sebagai kecocokan longgar).
    #    - Label detektor ada di level_bundle baris yang cocok -> OK.
    #    - Tidak ada baris indeks -> info (bukan mismatch).
    #    - Label berbeda -> mismatch, KECUALI pola ada di
    #      DETECTOR_VS_INDEX_DECISIONS (putusan tercatat).
    #    Hasil rinci ditulis ke docs/detector-vs-index.md oleh skrip
    #    terpisah (tools/dump_detector_vs_index.py); di sini hanya
    #    ringkasan + mismatch yang menggagalkan.
    derived_forms = {f for forms in DERIVED.values() for f in forms}
    checked9 = 0
    ok9 = 0
    info9 = 0
    loose9 = 0
    for fname, lists, regex_notes in (
            ("jlpt/metrik.py", jlpt, jlpt_regex),
            ("humanizer/metrik.py", hum, hum_regex),
            ("main.rs", rs, rs_regex)):
        entries = {}
        for lst in ALL_DETECTION_LISTS:
            if lst == "N3PLUS_WORDS":
                continue
            for pat, lab in lists.get(lst, {}).items():
                if pat in derived_forms:
                    continue
                # Bentuk kuno/slang tidak punya baris indeks JLPT
                # (indeks hanya memuat pola JLPT) — dilewati di sini.
                if lab in ("kuno", "slang"):
                    continue
                entries.setdefault(pat, lab)
        for key, lab in regex_notes.items():
            if lab in ("kuno", "slang"):
                continue
            entries.setdefault(key, lab)
        for pat, lab in sorted(entries.items()):
            checked9 += 1
            want = key_norm(pat)
            exact = [r for key, rs_ in by_pola.items()
                     for r in rs_ if key_norm(key) == want]
            # Kecocokan longgar: pola detektor terkandung dalam pola
            # indeks (mis. "がち" dalam "〜がちだ", "てみる" dalam
            # "Verb てみる"). Arah sebaliknya tidak dipakai (cocok palsu).
            loose_rows = [r for key, rs_ in by_pola.items()
                          for r in rs_
                          if want and len(key_norm(key)) >= 2
                          and want in key_norm(key)]
            rows = exact if exact else loose_rows
            if not rows:
                infos.append(f"DET-IDX [{fname}]: {pat} ({lab}) tidak ada di "
                             f"indeks gabungan (bukan mismatch)")
                info9 += 1
                continue
            if not exact:
                loose9 += 1
            # Label cocok kalau ada di bundle baris exact ATAU longgar
            # (mis. がち: exact "～がち" N2, longgar "〜がちだ" N3 — N3
            # didukung baris longgar, jadi cocok).
            got = {norm(r.get("level_bundle", "")) for r in rows}
            got_loose = {norm(r.get("level_bundle", ""))
                         for r in loose_rows}
            if norm(lab) in got or norm(lab) in got_loose:
                ok9 += 1
                continue
            if pat in DETECTOR_VS_INDEX_DECISIONS:
                ok9 += 1
                continue
            mismatches.append(
                f"DET-IDX [{fname}]: {pat} detektor {lab}, indeks "
                f"level_bundle {sorted(got | got_loose)} (baris: "
                f"{[r['pola'] for r in rows][:3]})")
    print(f"Bagian 9 (detektor vs indeks): {checked9} entri dicek, "
          f"{ok9} cocok, {info9} tanpa baris indeks, {loose9} kecocokan "
          f"longgar")

    print(f"\nPola dicek: {len(bundle)}")
    print(f"Mismatch: {len(mismatches)}")
    for m in mismatches:
        print("  - " + m)
    if infos:
        print("Info (bukan mismatch):")
        for i in infos:
            print("  - " + i)
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
