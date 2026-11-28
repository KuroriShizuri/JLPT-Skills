#!/usr/bin/env bash
# run_naturalness_vectors.sh — vektor kontrol naturalness v2.0.1
# (cross-check 3 repo humanizer: 21 ID baru + 4 metrik ritme + tell-word).
#
# Hanya humanizer metrik.py (Python) — Rust CLI TIDAK punya deteksi ID
# naturalness (hanya metrik ritme; lihat README Known limitations),
# jadi vektor ini Python saja. Yang dicek: "total temuan naturalness"
# + kehadiran ID yang diharapkan di daftar temuan.
#
# Vektor positif (harus ter-flag, total + ID persis):
#   tl24-pos.txt            専門家は指摘しています              -> 1 [JA-TL-24]
#   ai25-pos.txt            その変化を示しています              -> 1 [JA-AI-25]
#   tl26-pos.txt            決まりとなっています                -> 1 [JA-TL-26]
#   ai27-pos.txt            〜ではない。〜だ。                  -> 1 [JA-AI-27]
#   ai30-pos.txt            もちろんです                        -> 1 [JA-AI-30]
#   ai31-pos.txt            私の知識の範囲では                  -> 1 [JA-AI-31]
#   ai32-pos.txt            素晴らしいご質問ですね              -> 1 [JA-AI-32]
#   tl33-pos.txt            データ・ドリブン                    -> 1 [JA-TL-33]
#   ai34-pos.txt            本質的には                          -> 1 [JA-AI-34]
#   ai34-tellword-pos.txt   まず整理することにしました          -> 1 [JA-AI-34]
#   ai34-tellword2-pos.txt  確認しておきたいです                -> 1 [JA-AI-34]
#   ai35-pos.txt            本記事では                          -> 1 [JA-AI-35]
#   ai38-pos.txt            正直に言うと                        -> 1 [JA-AI-38]
#   ai39-pos.txt            体言止め 3x beruntun                -> 1 [JA-AI-39]
#   ai40-pos.txt            ここで重要なのは                    -> 1 [JA-AI-40]
#   ai43-pos.txt            emoji 😀                            -> 1 [JA-AI-43]
#   wr44-pos.txt            「」+“” + tell lain                -> 2 [JA-WR-44]
#   wr44-brackets-pos.txt   ()+（） + tell lain                 -> 2 [JA-WR-44]
#   cv-pos.txt              12 kalimat seragam (CV 0,10)        -> 1 [JA-CV]
# Vektor negatif (harus 0):
#   tl24-neg, ai25-neg, tl26-neg, ai27-neg, ai30-neg, ai31-neg,
#   ai32-neg, ai34-neg, ai35-neg, ai38-neg, ai40-neg,
#   tl33-neg-speaker (ハガネ・テツ： label pembicara),
#   tl33-neg-kanji-list (赤・青・黄), tl33-neg-kanji-name (田中・佐藤),
#   ai39-neg-2 (taigen-dome 2x saja),
#   ai39-neg-1-per-para (taigen-dome 1x per paragraf),
#   ai43-neg-note (♪ bukan emoji), ai43-neg-plain,
#   wr44-neg (tanda baca campur TANPA tell lain),
#   cv-neg (12 kalimat beragam, CV 0,75)
# Tell-word hanya-flag (total 0, flag muncul, skor tidak berubah):
#   tellword-flag-jimi.txt (地味), tellword-flag-keredo.txt (けれど)
#
# Pakai: bash tools/jlpt-check-rs/tests/run_naturalness_vectors.sh
# Keluar 0 bila semua 41 pemeriksaan lolos.
#
# Catatan desain vektor: tiap vektor ditulis bersih dari pola naturalness
# lain (akhiran keitai konsisten, tanpa konektor berulang, tanpa kata
# abstrak, kalimat <100 karakter, <4 koma) — diverifikasi dengan membaca
# daftar temuan metrik.py per vektor, bukan hanya totalnya. Dua jebakan
# yang sempat tertangkap saat penulisan: (1) 「整理します」 TIDAK cocok
# regex tell-word (butuh 整理する/すると/して) — vektor diperbaiki ke
# 「整理することにしました」; (2) tanda kutip ASCII " TIDAK memicu
# JA-WR-44 (butuh curly “ ”) — vektor memakai “ ”.

set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
PY="$ROOT/humanizer-jepang/scripts/metrik.py"
VDIR="$ROOT/tools/jlpt-check-rs/tests/naturalness-vectors"

fail=0
passed=0

out_of() {
  # out_of <berkas> -> seluruh output metrik.py humanizer
  python3 "$PY" "$1" 2>/dev/null
}

total_nat() {
  # total_nat <berkas> -> angka "total temuan naturalness"
  out_of "$1" | grep -E "^total temuan naturalness" | grep -o "[0-9]*$"
}

check() {
  # check <berkas> <harap-total> <id-yang-diharapkan-atau-kosong>
  local f="$VDIR/$1" want="$2" id="$3"
  local out total
  out=$(out_of "$f")
  total=$(echo "$out" | grep -E "^total temuan naturalness" | grep -o "[0-9]*$")
  if [ "$total" != "$want" ]; then
    echo "GAGAL $1: total=$total (harap $want)"
    fail=1
    return
  fi
  if [ -n "$id" ] && ! echo "$out" | grep -q "$id\]"; then
    echo "GAGAL $1: total=$total benar, tapi ID $id tidak muncul"
    fail=1
    return
  fi
  echo "OK   $1: total=$total${id:+ ID $id}"
  passed=$((passed + 1))
}

check_flag() {
  # check_flag <berkas> <kata> — total 0 DAN baris flag tell-word muncul
  local f="$VDIR/$1" word="$2"
  local out total
  out=$(out_of "$f")
  total=$(echo "$out" | grep -E "^total temuan naturalness" | grep -o "[0-9]*$")
  if [ "$total" != "0" ]; then
    echo "GAGAL $1: total=$total (harap 0, flag-only)"
    fail=1
    return
  fi
  if ! echo "$out" | grep -q "tell-word $word:"; then
    echo "GAGAL $1: total=0 benar, tapi flag tell-word $word tidak muncul"
    fail=1
    return
  fi
  echo "OK   $1: total=0 + flag tell-word $word"
  passed=$((passed + 1))
}

# --- positif: 15 ID otomatis + JA-CV + JA-WR-44 (2 varian) ---
check tl24-pos.txt 1 JA-TL-24
check ai25-pos.txt 1 JA-AI-25
check tl26-pos.txt 1 JA-TL-26
check ai27-pos.txt 1 JA-AI-27
check ai30-pos.txt 1 JA-AI-30
check ai31-pos.txt 1 JA-AI-31
check ai32-pos.txt 1 JA-AI-32
check tl33-pos.txt 1 JA-TL-33
check ai34-pos.txt 1 JA-AI-34
check ai34-tellword-pos.txt 1 JA-AI-34
check ai34-tellword2-pos.txt 1 JA-AI-34
check ai35-pos.txt 1 JA-AI-35
check ai38-pos.txt 1 JA-AI-38
check ai39-pos.txt 1 JA-AI-39
check ai40-pos.txt 1 JA-AI-40
check ai43-pos.txt 1 JA-AI-43
check wr44-pos.txt 2 JA-WR-44
check wr44-brackets-pos.txt 2 JA-WR-44
check cv-pos.txt 1 JA-CV

# --- negatif ---
check tl24-neg.txt 0 ""
check ai25-neg.txt 0 ""
check tl26-neg.txt 0 ""
check ai27-neg.txt 0 ""
check ai30-neg.txt 0 ""
check ai31-neg.txt 0 ""
check ai32-neg.txt 0 ""
check tl33-neg-speaker.txt 0 ""
check tl33-neg-kanji-list.txt 0 ""
check tl33-neg-kanji-name.txt 0 ""
check ai34-neg.txt 0 ""
check ai35-neg.txt 0 ""
check ai38-neg.txt 0 ""
check ai39-neg-2.txt 0 ""
check ai39-neg-1-per-para.txt 0 ""
check ai40-neg.txt 0 ""
check ai43-neg-note.txt 0 ""
check ai43-neg-plain.txt 0 ""
check wr44-neg.txt 0 ""
check cv-neg.txt 0 ""

# --- tell-word hanya-flag ---
check_flag tellword-flag-jimi.txt "地味"
check_flag tellword-flag-keredo.txt "けれど"

echo "Naturalness vectors: $passed/41 LOLOS"
[ "$fail" = 0 ] && exit 0 || exit 1
