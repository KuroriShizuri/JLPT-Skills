#!/usr/bin/env python3
"""dump_detector_vs_index.py — hasil rinci Bagian 9 checker.

Membaca daftar detektor (jlpt + humanizer + Rust) dan indeks gabungan,
lalu menulis docs/detector-vs-index.md:
  - ringkasan (jumlah entri, cocok, tanpa baris, longgar)
  - daftar entri TANPA baris indeks (info)
  - daftar putusan V2 (pola yang label detektornya pernah berbeda dari
    indeks, dan bagaimana diselesaikan)
Jalankan dari root bundle: python3 tools/dump_detector_vs_index.py
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_consistency as cc

INDEX = ROOT / "jlpt" / "data" / "grammar" / "grammar-index-combined.csv"


def main():
    jlpt = cc.parse_py_lists(cc.JLPT_PY)
    hum = cc.parse_py_lists(cc.HUM_PY)
    rs = cc.parse_rs_lists(cc.RUST)
    jlpt_regex = cc.parse_py_regex_notes(cc.JLPT_PY)
    hum_regex = cc.parse_py_regex_notes(cc.HUM_PY)
    rs_regex = rs.get("REGEX_NOTES", {})

    with open(INDEX, encoding="utf-8") as f:
        index_rows = list(csv.DictReader(f))
    by_pola = {}
    for r in index_rows:
        by_pola.setdefault(r["pola"], []).append(r)

    derived_forms = {f for forms in cc.DERIVED.values() for f in forms}

    # Kumpulkan entri unik (pola -> label) dari ketiga berkas.
    entries = {}
    per_file = {}
    for fname, lists, regex_notes in (
            ("jlpt/metrik.py", jlpt, jlpt_regex),
            ("humanizer/metrik.py", hum, hum_regex),
            ("main.rs", rs, rs_regex)):
        file_entries = {}
        for lst in cc.ALL_DETECTION_LISTS:
            if lst == "N3PLUS_WORDS":
                continue
            for pat, lab in lists.get(lst, {}).items():
                if pat in derived_forms or lab in ("kuno", "slang"):
                    continue
                file_entries.setdefault(pat, lab)
        for key, lab in regex_notes.items():
            if lab in ("kuno", "slang"):
                continue
            file_entries.setdefault(key, lab)
        per_file[fname] = file_entries
        for pat, lab in file_entries.items():
            if pat in entries and entries[pat] != lab:
                print(f"PERINGATAN: {pat} label berbeda antar berkas",
                      file=sys.stderr)
            entries.setdefault(pat, lab)

    rows_out = []  # (pola, label, status, baris_indeks, bundle)
    loose_out = []  # (pola, label, baris_indeks) — tanpa kecocokan exact
    n_ok = n_info = n_loose = 0
    for pat, lab in sorted(entries.items()):
        want = cc.key_norm(pat)
        exact = [r for key, rs_ in by_pola.items()
                 for r in rs_ if cc.key_norm(key) == want]
        loose_rows = [r for key, rs_ in by_pola.items()
                      for r in rs_
                      if want and len(cc.key_norm(key)) >= 2
                      and want in cc.key_norm(key)]
        rows = exact if exact else loose_rows
        if not rows:
            rows_out.append((pat, lab, "INFO (tanpa baris indeks)", "", ""))
            n_info += 1
            continue
        if not exact:
            n_loose += 1
            loose_out.append((pat, lab, "; ".join(
                f"{r['pola']} [{r.get('level_bundle','')}]"
                for r in loose_rows[:4])))
        got = {cc.norm(r.get("level_bundle", "")) for r in rows}
        got_loose = {cc.norm(r.get("level_bundle", "")) for r in loose_rows}
        status = "OK" if (cc.norm(lab) in got or cc.norm(lab) in got_loose) else "MISMATCH"
        if status == "OK":
            n_ok += 1
        idx_str = "; ".join(f"{r['pola']} [{r.get('level_bundle','')}]"
                            for r in rows[:4])
        rows_out.append((pat, lab, status, idx_str,
                         ", ".join(sorted(got | got_loose))))
    n_total = len(rows_out)

    md = []
    md.append("# Detektor vs Indeks Gabungan — Hasil Pemeriksaan (V2 + U1–U5, Ronde 4 + v2.0.1 + fix1)\n")
    md.append("Dihasilkan oleh `tools/dump_detector_vs_index.py` dari "
              "`tools/check_consistency.py` Bagian 9. Setiap entri detektor "
              "(semua daftar, Python jlpt + humanizer + Rust) dibandingkan "
              "dengan `level_bundle` di "
              "`jlpt/data/grammar/grammar-index-combined.csv` (993 baris).\n")
    md.append("## Ringkasan\n")
    md.append(f"- Entri detektor unik dicek: **{n_total}** "
              f"(per berkas: jlpt {len(per_file['jlpt/metrik.py'])}, "
              f"humanizer {len(per_file['humanizer/metrik.py'])}, "
              f"Rust {len(per_file['main.rs'])})\n")
    md.append(f"- Cocok dengan indeks: **{n_ok}**\n")
    md.append(f"- Tanpa baris indeks (info, bukan mismatch): **{n_info}**\n")
    md.append(f"- Kecocokan longgar (pola detektor terkandung dalam pola "
              f"indeks, mis. `てみる` dalam `Verb てみる`): **{n_loose}**\n")
    md.append("- Mismatch yang belum terselesaikan: "
              f"**{sum(1 for r in rows_out if r[2] == 'MISMATCH')}**\n")
    md.append("\nMetode: kecocokan exact (setelah normalisasi spasi/tilde/～ "
              "awal) dulu; kalau tidak ada, kecocokan longgar (pola detektor "
              "terkandung dalam pola indeks). Arah sebaliknya TIDAK dipakai "
              "(menghasilkan cocok palsu, mis. `てほしい` cocok ke `〜ほしい` "
              "atau `たらいいのに` cocok ke `〜たら`). Label cocok kalau ada "
              "di `level_bundle` baris exact ATAU longgar. Bentuk kuno/slang "
              "dilewati (indeks hanya memuat pola JLPT); bentuk turunan "
              "(DERIVED) dilewati (diverifikasi terhadap pola dasarnya di "
              "Bagian 3 checker); kata N3+ (N3PLUS_WORDS) dilewati (kosakata, "
              "bukan pola tata bahasa).\n")
    md.append("\n## Putusan V2 (pola yang labelnya pernah berbeda dari indeks)\n")
    md.append("Setiap baris: pola | label detektor (akhir) | level_bundle "
              "indeks | putusan + dasar.\n")
    decisions = [
        ("にあたって", "N2", "N2 (jpnotes)", "Dipindah N1 → N2 (V2). Data lokal tegas: baris indeks jpnotes N2."),
        ("に先立って", "N2", "N2 (jpnotes)", "Dipindah N1 → N2 (V2). Data lokal tegas: baris indeks jpnotes N2."),
        ("ねばならない", "N2", "N2 (hanabira, baris 644)", "Dipindah N1 → N2 (V2). Opus menduga N2 [Belum terverifikasi]; data lokal (hanabira N2) mendukung N2."),
        ("にかけて", "N3", "N2/N3/N2 (campuran)", "Dipindah N2 → N3 (V2). Indeks punya 3 baris (N2, N3, N2); N3 didukung salah satu baris; label N3 dipakai."),
        ("せいか", "N2→N3", "N3", "Dipindah N2 → N3 (V2). Indeks N3."),
        ("かと思うと, つつある, ないわけにはいかない, にわたって, ものではない, ものなら, 一方だ, 次第", "N2", "N2", "Dipindah N3 → N2 (V2, 8 pola). Indeks bundle N2 untuk semuanya (level tersulit dari sumber yang berbeda). v2.0.1: とは限らない dan わけだ dipindah ke N3 (Bunpro N3 terverifikasi); v2.0.1 fix1: くせに, うちに, に決まって, 気味, っぱなし, っぽい dipindah ke N3 (riset kedua) — lihat entri baru di bawah."),
        ("とは限らない", "N3", "N2 (hanabira) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'とは限らない (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); jpnotes N3; hanabira N2 berbeda. Detektor + indeks bundle diubah ke N3."),
        ("わけだ", "N3", "N2 (hanabira) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'わけだ (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); hanabira N2/N3; jpnotes N4. Detektor + indeks bundle diubah ke N3."),
        ("てしかたがない / てしょうがない", "N2", "N2 (jpnotes) → N2 (putusan)", "Dipindah N3 → N2 (v2.0.1). Bunpro N2 TERVERIFIKASI via point てしょうがない (judul halaman 'てしょうがない (JLPT N2) | Bunpro', pencarian web 29 Nov 2026); jpnotes N2; JLPTsensei N3 (halaman khusus, terverifikasi fix2) + edewakaru/Tomoshi N3 berbeda — putusan N2 BERTAHAN (Opus T3; Bunpro menang bila sumber berbeda). Detektor + baris tabel + indeks bundle diubah ke N2. Entri batang てしかたが/てしょうが ditambahkan (bentuk sopan てしかたがありません/てしょうがありません; guard: lewati bila diikuti 'ない', supaya bentuk polos tidak terhitung ganda)."),
        ("なければならない", "— (tidak ada; pola N5 tidak dideteksi)", "N5 (jpnotes) → N5 (putusan)", "Dipindah N4 → N5 (v2.0.1 fix2, membatalkan perubahan v2.0.1 A). Opus T1: Minna I Bab 17 ('bentuk harus', sama seperti たり Bab 19) + mayoritas N5 6 vs 2 (JLPTsensei; jpnotes pelajaran 06; nihongotojapan; nihongofree; jlptopencatalogue vs Bunpro N4 + hanabira N4). Detektor (2 entri N4 dihapus, jlpt + Rust) + baris tabel + indeks bundle dikembalikan ke N5."),
        ("ところだ", "N4", "N4 (jpnotes, baris 398)", "Dipindah N3 → N4 (V2) + baris tabel (putusan N4). Indeks jpnotes N4. Riset kedua (v2.0.1 fix1) mempertahankan N4: mayoritas N4 + DoJG Basic hal. 496; NihongoShark: merentang N4/N3 menurut fungsi; JLPTPass N3 berbeda; Minna Bab 31 BUKAN ところだ (isi Bab 31 diperiksa)."),
        ("ずに", "N3", "N3 (hanabira + jpnotes, baris 163)", "Dipindah N4 → N3 (V6) + baris tabel (putusan N3)."),
        ("てみる", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 40). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1)."),
        ("てほしい", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, hanabira N4 + Minna bab 13). Indeks \"Verb て ほしい\" bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1)."),
        ("らしい", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi (v2.0.1)."),
        ("おかげで", "N3", "N3 (indeks) → N3 (putusan)", "Dipindah N4 → N3 (v2.0.1). Bunpro N3 TERVERIFIKASI (judul halaman 'おかげで (JLPT N3) | Bunpro', pencarian web 29 Nov 2026); hanabira N3 + jpnotes N3 sepakat. Detektor + baris tabel + indeks bundle diubah ke N3."),
        ("ようと思う", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 31). Indeks bundle diubah ke N4."),
        ("ばよかった", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 35 bentuk 〜ば). Indeks bundle diubah ke N4. Entri N4 baru (sebelumnya hanya di catatan ばいいのに). Bunpro N4 terverifikasi (v2.0.1)."),
        ("ても", "N4", "N3 (indeks) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4). Dasar N4: jpnotes N4 (pelajaran 30, yang mengajarkan 〜ても) + hanabira N4 (〜てもいい); hanabira N3 (〜ても polos) berbeda. Bunpro: halaman grammar-point tidak ditemukan setelah 3 percobaan (v2.0.1)."),
        ("たら", "N4", "N4 (Bunpro) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4). Bunpro N4 TERVERIFIKASI (judul halaman \"たら (日本語能力試験 N4) | Bunpro\", pencarian web 29 Nov 2026); jpnotes N5 adalah level pelajaran (09–10); hanabira tidak punya entri 〜たら polos, tapi tiga pola N4 dibangun di atasnya (〜たらいい, 〜たらどうですか, 〜たらいかがですか)."),
        ("たがる", "N4", "N5 (jpnotes) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4). Baris gabungan \"〜たい / 〜たがる / 〜ほしい\" dipecah jadi 3 baris; 〜たがる bundle N4. hanabira tidak punya entri; Minna 1–50 tidak mengajarkan 〜たがる — dasar terlemah di antara 10 baris U1. Bunpro N4 terverifikasi (v2.0.1) — memperkuat putusan."),
        ("たり", "N5", "N5 (jpnotes, baris 233) → N5 (putusan)", "Dipindah N4 → N5 (v2.0.1 fix1). Minna I Bab 19 + 3 label N5 (hane-app, japanesewithhikari, nihongojouzu); 1 suara N4 (nihongotojapan) kalah. Baris tabel + indeks bundle diubah ke N5; entri detektor dihapus dari N4_PATTERNS (jlpt + Rust); guard_tari dihapus. Bunpro tidak ditemukan setelah 3 percobaan (v2.0.1); たり～たりする ada di indeks Grammar Library Bunpro tanpa label level. v2.0.1 fix2 (Opus T4): baris indeks 〜たり〜たり (hanabira N4, baris 231) level_bundle-nya diubah ke N5 — inkonsistensi lama selesai."),
        ("なら", "N4", "N5 (jpnotes, baris 522) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 35). Bunpro N4 terverifikasi (v2.0.1)."),
        ("んだ", "N4", "N5 (jpnotes, baris 656) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 26 〜んです). Bunpro tidak ditemukan setelah 3 percobaan (v2.0.1). Riset kedua (v2.0.1 fix1) mempertahankan N4 (makna penjelas): Minna II Bab 26 terkonfirmasi; NihongoShark N4; fungsi kesimpulan-dari-fakta (N2) adalah makna berbeda."),
        ("がち", "N3", "N2 (hanabira) + N3 (jpnotes, がちだ)", "Detektor tetap N3. Indeks punya dua baris: \"～がち\" hanabira N2 dan \"〜がちだ\" jpnotes N3 (pelajaran 42 N3) — N3 didukung baris jpnotes."),
        ("ばかりだ", "N3", "N2 (hanabira) → N3 (putusan)", "Detektor tetap N3 + baris tabel (putusan N3). Bunpro N3 TERVERIFIKASI (judul halaman \"ばかりだ (日本語能力試験 N3) | Bunpro\", pencarian web 29 Nov 2026; nomor grammar-point tidak tercantum). hanabira N2 berbeda. Indeks bundle diubah ke N3. Guard ronde 4 (U2): detektor hanya menandai Verb-て + ばかりだ (言ってばかりだ); 〜たばかり dan Nばかり (雨ばかりだ) tidak ditandai — makna N4 yang tidak bisa dibedakan dari kata benda + ばかりだ. v2.0.1: guard diperluas — てばかりいる/います/いた/いました/いて/いない/いれば/てばかりで ikut ditandai; bentuk kamus + ばかりだ tidak terdeteksi."),
        ("ないで", "N4", "N3 (hanabira) → N4 (putusan)", "Detektor tetap N4 + baris tabel (putusan N4, Minna bab 34). Indeks bundle diubah ke N4. Bunpro N4 terverifikasi via pengumuman resmi (v2.0.1)."),
        ("くせに", "N3", "N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: 7 suara N3 + absen dari daftar N2 JLPTsensei; 3 suara N2 berbeda. Detektor + indeks bundle diubah ke N3. Dugaan Opus (N3) kini didukung riset kedua."),
        ("うちに", "N3", "N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Bunpro N3 TERVERIFIKASI (temuan EGM, judul halaman 'うちに (JLPT N3) | Bunpro'); riset kedua: 5 suara N3 vs 1 suara N2 (JLPTPass). Detektor + indeks bundle diubah ke N3."),
        ("に決まって", "N3", "N2 (hanabira N2; jpnotes N3) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTPass N3 + Nihongo no Mori N3; nihongotojapan N2 + flyjapan N2 berbeda. fix2 (Opus T2): nihongo-net N3 (sumber langsung, terverifikasi) menggantikan kutipan grasp.study; Bunpro N2 (judul halaman terverifikasi fix2) berbeda. Putusan N3 DITUTUP Opus. Detektor + indeks bundle diubah ke N3."),
        ("気味", "N3", "N2 (hanabira N2; jpnotes N3) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: 4 suara N3 vs 1 suara N2 (cotoacademy). Detektor + indeks bundle diubah ke N3."),
        ("っぱなし", "N3", "N2 (hanabira N2/N3; jpnotes N3) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTsensei daftar N3 hal. 3 baris 97 + Coto N3 + hane-app N3 + grasp.study N3 + pandaikotoba N3; 1 suara N2 (nihongotojapan) + outlier N1 (yomimaru) berbeda. Detektor + indeks bundle diubah ke N3."),
        ("っぽい", "N3", "N2 (hanabira N2; jpnotes N3/N5) → N3 (putusan)", "Dipindah N2 → N3 (v2.0.1 fix1). Riset kedua: JLPTsensei daftar N3 hal. 3 baris 98 + japanesewithhikari N3 + nihongotojapan N3 + gokugoku N3 + hane-app daftar N3 #139; 1 suara N2 (nihongo-net) berbeda. Detektor + indeks bundle diubah ke N3."),
        ("ものか", "N2", "N2 (jpnotes, \"〜ないものか\")", "Detektor N2 = indeks N2. Dugaan Opus (N2) cocok dengan data lokal. Bukan N1 — label \"(N1)\" di brief awal salah; kode menaruhnya di N2_PATTERNS."),
        ("ものではない", "N2", "N2 (hanabira, baris 779)", "Pola mandiri N2, BUKAN turunan ものだ (N3). Dihapus dari DERIVED checker ronde 3 — sebelumnya memaksa label N3 dan menimbulkan mismatch palsu."),
        ("ものです", "N3", "N4 (baris perbandingan, BUKAN pola)", "Bentuk turunan ものだ (N3). Baris indeks yang cocok (\"形式名词收尾对比\", jpnotes N4) adalah tabel perbandingan, bukan pola — dicocokkan palsu. Dilewati di Bagian 9 (DERIVED)."),
    ]
    for pola, det, idx, putusan in decisions:
        md.append(f"- **{pola}** — detektor {det}; indeks {idx}. {putusan}\n")
    md.append("\n## Entri tanpa baris indeks (info)\n")
    md.append("Pola-pola ini tidak punya baris sendiri di indeks gabungan "
              "(hanabira + jpnotes). Bukan mismatch — dasarnya bukan sumber "
              "indeks, atau bentuk turunan tanpa baris sendiri.\n")
    for pat, lab, status, idx_str, bundle in rows_out:
        if status.startswith("INFO"):
            md.append(f"- `{pat}` ({lab})\n")
    md.append("\n## Entri dengan kecocokan longgar\n")
    md.append("Entri-entri ini tidak punya baris indeks yang sama persis "
              "(setelah normalisasi) — labelnya dicocokkan dengan baris "
              "indeks yang MENGANDUNG pola detektor. Daftar ini ditampilkan "
              "penuh supaya kecocokan longgar tidak menyembunyikan mismatch "
              "yang sebenarnya (permintaan validasi ronde 4). Jumlah di "
              "sini adalah entri UNIK; checker menghitung 144 kecocokan "
              "longgar di tiga berkas (jlpt + humanizer + Rust).\n")
    for pat, lab, idx_str in loose_out:
        md.append(f"- `{pat}` ({lab}) → {idx_str}\n")
    md.append("\n## Tabel rinci (semua entri)\n")
    md.append("| pola | label detektor | status | baris indeks (level_bundle) |\n")
    md.append("|---|---|---|---|\n")
    for pat, lab, status, idx_str, bundle in rows_out:
        md.append(f"| {pat} | {lab} | {status} | {idx_str} |\n")

    out = ROOT / "docs" / "detector-vs-index.md"
    out.write_text("".join(md), encoding="utf-8")
    print(f"ditulis {out}: {n_total} entri, {n_ok} OK, {n_info} INFO, "
          f"{sum(1 for r in rows_out if r[2]=='MISMATCH')} MISMATCH")


if __name__ == "__main__":
    main()
